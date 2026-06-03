"""
Async bot runner — wraps the SMC strategy engine.
"""

from __future__ import annotations
import asyncio
import sys
import os
from datetime import datetime, date, timezone
from typing import Optional

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api.state import bot_state
from api.ws_manager import ws_manager
from api.database import AsyncSessionLocal
from api.models import EquitySnapshot
from api.broadcaster import broadcast_signal

MT5_AVAILABLE = False
try:
    import config
    from mt5_connector import MT5Connector
    from strategy import SMCStrategy
    from news_filter import NewsFilter
    MT5_AVAILABLE = True
except ImportError:
    pass

PRICE_POLL_INTERVAL = 5
RECONNECT_INTERVAL  = 30

class BotRunner:
    def __init__(self):
        self._connector: Optional[object] = None
        self._strategy: Optional[object] = None
        self._news_filter: Optional[object] = None
        self._symbol_info: Optional[dict] = None
        self._running = False
        self._tracked_tickets: dict = {}

    async def start(self):
        self._running = True
        asyncio.create_task(self._price_poller(), name="price_poller")
        asyncio.create_task(self._cycle_runner(), name="cycle_runner")

    async def stop(self):
        self._running = False
        if self._connector and MT5_AVAILABLE:
            await asyncio.to_thread(self._connector.disconnect)
        bot_state.update(status="DISCONNECTED", mt5_connected=False)

    async def _connect(self) -> bool:
        if not MT5_AVAILABLE:
            bot_state.update(status="DISCONNECTED", mt5_connected=False)
            return False
        try:
            self._connector = MT5Connector(
                login=config.MT5_LOGIN, password=config.MT5_PASSWORD,
                server=config.MT5_SERVER, mt5_path=config.MT5_PATH,
            )
            connected = await asyncio.to_thread(self._connector.connect)
            if not connected:
                bot_state.update(status="DISCONNECTED", mt5_connected=False)
                return False

            self._symbol_info = await asyncio.to_thread(self._connector.get_symbol_info, config.SYMBOL)
            self._strategy = SMCStrategy()
            self._news_filter = NewsFilter(window_minutes=config.NEWS_FILTER_WINDOW_MINUTES) if config.NEWS_FILTER_ENABLED else None

            bot_state.update(status="RUNNING", mt5_connected=True)
            return True
        except Exception as exc:
            bot_state.update(status="DISCONNECTED", mt5_connected=False, last_cycle_error=str(exc))
            return False

    async def _price_poller(self):
        while self._running:
            try:
                if self._connector and bot_state.get("mt5_connected"):
                    bid, ask = await asyncio.to_thread(self._connector.get_current_price, config.SYMBOL)
                    if bid and ask:
                        spread = round(ask - bid, 5)
                        now = datetime.now(timezone.utc)
                        bot_state.update(bid=bid, ask=ask, spread=spread, price_updated_at=now)
                        await ws_manager.broadcast("price_update", {"bid": bid, "ask": ask, "spread": spread, "timestamp": now.isoformat()})
            except Exception: pass
            await asyncio.sleep(PRICE_POLL_INTERVAL)

    async def _cycle_runner(self):
        connected = await self._connect()
        while self._running:
            if not bot_state.get("is_halted"):
                await self._run_one_cycle()
            await asyncio.sleep(config.CHECK_INTERVAL_SECONDS if MT5_AVAILABLE else 60)

    async def _run_one_cycle(self):
        try:
            now = datetime.now(timezone.utc)
            account = await asyncio.to_thread(self._connector.get_account_info)
            if not account: return

            bot_state.update(balance=account["balance"], equity=account["equity"], margin=account["margin"], free_margin=account["free_margin"])
            
            # Session check
            in_session = self._strategy.is_tradeable_session_now()
            bot_state.update(in_trading_session=in_session)
            if not in_session:
                bot_state.update(status="PAUSED_SESSION")
                return

            df = await asyncio.to_thread(self._connector.get_rates, config.SYMBOL, config.TIMEFRAME, config.NUM_BARS)
            df_h4 = await asyncio.to_thread(self._connector.get_rates, config.SYMBOL, "H4", 50)
            if df is None or len(df) < 50: return

            df_ind = self._strategy.add_indicators(df)
            htf_bias = self._strategy.get_htf_bias(df_h4)
            signal = self._strategy.signal_at(df_ind, len(df_ind) - 1, htf_bias=htf_bias)
            
            latest = df_ind.iloc[-1]
            bot_state.update(
                signal=signal,
                htf_bias=htf_bias,
                structure=latest["structure"],
                order_block=bool(latest["ob_bullish"] or latest["ob_bearish"]),
                fvg=bool(latest["fvg_up"] or latest["fvg_down"]),
                liquidity_sweep=bool(latest["sweep_up"] or latest["sweep_down"]),
                rsi=float(latest.get("rsi", 0)),
                last_cycle_at=now
            )
            
            await ws_manager.broadcast("signal_update", bot_state.to_dict())

        except Exception as e:
            bot_state.update(last_cycle_error=str(e))

bot_runner = BotRunner()
