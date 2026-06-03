"""
Shared in-memory bot state.
"""

from __future__ import annotations
import threading
from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Optional, List, Dict, Any


@dataclass
class _State:
    # ── Connection ────────────────────────────────────────────────────────────
    mt5_connected: bool = False

    # ── Bot status ────────────────────────────────────────────────────────────
    status: str = "INITIALIZING"
    is_halted: bool = False
    halt_reason: Optional[str] = None
    halted_at: Optional[datetime] = None

    # ── Signal ────────────────────────────────────────────────────────────────
    signal: str = "HOLD"
    signal_type: Optional[str] = None
    signal_time: Optional[datetime] = None
    signal_history: List[Dict] = field(default_factory=list)

    # ── SMC Indicators ───────────────────────────────────────────────────────
    structure: Optional[str] = None
    order_block: bool = False
    fvg: bool = False
    liquidity_sweep: bool = False
    rsi: float = 0.0

    # ── H4 trend filter ───────────────────────────────────────────────────────
    htf_bias: str = "NEUTRAL"

    # ── Live price ────────────────────────────────────────────────────────────
    bid: float = 0.0
    ask: float = 0.0
    spread: float = 0.0
    price_updated_at: Optional[datetime] = None

    # ── Account ───────────────────────────────────────────────────────────────
    balance: float = 0.0
    equity: float = 0.0
    margin: float = 0.0
    free_margin: float = 0.0
    leverage: int = 0

    # ── Daily drawdown ────────────────────────────────────────────────────────
    daily_start_balance: float = 0.0
    daily_start_date: Optional[date] = None
    daily_drawdown_pct: float = 0.0

    # ── Open positions ────────────────────────────────────────────────────────
    positions: List[Dict] = field(default_factory=list)

    # ── Lot sizing ────────────────────────────────────────────────────────────
    current_lot_size: float = 0.0
    sl_distance: float = 0.0
    risk_amount: float = 0.0

    # ── News filter ───────────────────────────────────────────────────────────
    news_blocked: bool = False
    next_news_title: Optional[str] = None
    next_news_time: Optional[datetime] = None
    news_resumes_at: Optional[datetime] = None

    # ── Session ───────────────────────────────────────────────────────────────
    in_trading_session: bool = False

    # ── Cycle metadata ────────────────────────────────────────────────────────
    last_cycle_at: Optional[datetime] = None
    last_cycle_error: Optional[str] = None


class SharedBotState:
    def __init__(self):
        self._data = _State()
        self._lock = threading.Lock()

    def snapshot(self) -> _State:
        with self._lock:
            import copy
            return copy.copy(self._data)

    def get(self, key: str, default=None):
        with self._lock:
            return getattr(self._data, key, default)

    def update(self, **kwargs):
        with self._lock:
            for key, value in kwargs.items():
                if hasattr(self._data, key):
                    setattr(self._data, key, value)

    def push_signal_history(self, signal: str, signal_type: Optional[str], ts: datetime):
        with self._lock:
            entry = {"signal": signal, "signal_type": signal_type, "timestamp": ts.isoformat()}
            self._data.signal_history = [entry] + self._data.signal_history[:9]

    def to_dict(self) -> Dict[str, Any]:
        with self._lock:
            d: Dict[str, Any] = {}
            for key, value in self._data.__dict__.items():
                if isinstance(value, datetime):
                    d[key] = value.isoformat()
                elif isinstance(value, date):
                    d[key] = value.isoformat()
                else:
                    d[key] = value
            return d

bot_state = SharedBotState()
shared_state = bot_state
