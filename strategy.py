import pandas as pd
import numpy as np
from datetime import datetime, timezone
from logger import setup_logger

logger = setup_logger()

PIP_SIZE = 0.10  # 1 pip on XAUUSD = $0.10

class SMCStrategy:
    """
    XAUUSD Smart Money Concepts (SMC) Strategy
    -----------------------------------------
    Logic: Bias + Sweep + CHoCH + OB/FVG Mitigation.
    """

    def __init__(self, ob_lookback=20, fvg_min_size=0.5, session_start_utc=7.0, session_end_utc=21.0, 
                 sl_pips=15, tp_pips=25, max_spread_pips=6):
        self.ob_lookback = ob_lookback
        self.fvg_min_size = fvg_min_size
        self.session_start_utc = session_start_utc
        self.session_end_utc = session_end_utc
        self.sl_pips = sl_pips
        self.tp_pips = tp_pips
        self.max_spread_pips = max_spread_pips
        self.last_signal = "HOLD"

    def is_tradeable_session_now(self):
        now = datetime.now(timezone.utc)
        h = now.hour + now.minute / 60.0
        return self.session_start_utc <= h < self.session_end_utc

    def is_tradeable_session_at(self, ts):
        if pd.isna(ts): return False
        ts = pd.Timestamp(ts)
        if ts.tzinfo is None: ts = ts.tz_localize("UTC")
        h = ts.hour + ts.minute / 60.0
        return self.session_start_utc <= h < self.session_end_utc

    def identify_market_structure(self, df):
        df = df.copy()
        df['structure'] = None
        if len(df) < 2: return df
        last_high = df['high'].iloc[0]
        last_low = df['low'].iloc[0]
        trend = "NEUTRAL"
        for i in range(1, len(df)):
            if df['high'].iloc[i] > last_high:
                df.at[df.index[i], 'structure'] = "CHoCH_UP" if trend == "BEARISH" else "BOS_UP"
                last_high = df['high'].iloc[i]
                trend = "BULLISH"
            if df['low'].iloc[i] < last_low:
                df.at[df.index[i], 'structure'] = "CHoCH_DOWN" if trend == "BULLISH" else "BOS_DOWN"
                last_low = df['low'].iloc[i]
                trend = "BEARISH"
        return df

    def identify_fvg(self, df):
        df = df.copy()
        df['fvg_up'] = (df['low'].shift(-1) > df['high'].shift(1)) & (df['low'].shift(-1) - df['high'].shift(1) > self.fvg_min_size)
        df['fvg_down'] = (df['high'].shift(-1) < df['low'].shift(1)) & (df['low'].shift(1) - df['high'].shift(-1) > self.fvg_min_size)
        return df

    def identify_order_blocks(self, df):
        df = self.identify_market_structure(df)
        df['ob_bullish'] = False
        df['ob_bearish'] = False
        for i in range(1, len(df)):
            if df['structure'].iloc[i] == "BOS_UP":
                for j in range(i-1, max(0, i-self.ob_lookback), -1):
                    if df['close'].iloc[j] < df['open'].iloc[j]:
                        df.at[df.index[j], 'ob_bullish'] = True
                        break
            if df['structure'].iloc[i] == "BOS_DOWN":
                for j in range(i-1, max(0, i-self.ob_lookback), -1):
                    if df['close'].iloc[j] > df['open'].iloc[j]:
                        df.at[df.index[j], 'ob_bearish'] = True
                        break
        return df

    def identify_liquidity_sweeps(self, df):
        df = df.copy()
        df['prev_high'] = df['high'].shift(1).rolling(window=10).max()
        df['prev_low'] = df['low'].shift(1).rolling(window=10).min()
        df['sweep_up'] = (df['high'] > df['prev_high']) & (df['close'] < df['prev_high'])
        df['sweep_down'] = (df['low'] < df['prev_low']) & (df['close'] > df['prev_low'])
        return df

    def add_indicators(self, df):
        df = self.identify_order_blocks(df)
        df = self.identify_fvg(df)
        df = self.identify_liquidity_sweeps(df)
        return df

    def get_htf_bias(self, df_h4):
        if df_h4 is None or len(df_h4) < 20: return "NEUTRAL"
        df = self.identify_market_structure(df_h4)
        structs = df[df['structure'].notnull()]['structure']
        if structs.empty: return "NEUTRAL"
        last = structs.iloc[-1]
        return "BULLISH" if "UP" in last else "BEARISH" if "DOWN" in last else "NEUTRAL"

    def signal_at(self, df, i, htf_bias="NEUTRAL"):
        if i < 5: return "HOLD"
        bar = df.iloc[i]
        if "time" in df.columns and not self.is_tradeable_session_at(bar["time"]): return "HOLD"
        
        window = df.iloc[i-5:i+1]
        latest = window.iloc[-1]
        if htf_bias == "BULLISH":
            if latest['sweep_down'] or any("CHoCH_UP" == s for s in window['structure']): return "BUY"
        elif htf_bias == "BEARISH":
            if latest['sweep_up'] or any("CHoCH_DOWN" == s for s in window['structure']): return "SELL"
        return "HOLD"

    def calculate_sl_tp(self, order_type, entry_price, df, rr_ratio=3.0, spread=0.0):
        if order_type == "BUY":
            sl = round(df['low'].tail(10).min() - 0.2, 2)
            sl_dist = entry_price - sl
            tp = round(entry_price + (sl_dist * rr_ratio), 2)
        else:
            sl = round(df['high'].tail(10).max() + 0.2, 2)
            sl_dist = sl - entry_price
            tp = round(entry_price - (sl_dist * rr_ratio), 2)
        return sl, tp

    def calculate_position_size(self, balance, risk_percent, sl_distance, symbol_info):
        if sl_distance <= 0: return symbol_info["volume_min"]
        risk_amount = balance * (risk_percent / 100.0)
        lot_size = risk_amount / (sl_distance * symbol_info["trade_contract_size"])
        step = symbol_info["volume_step"]
        lot_size = max(symbol_info["volume_min"], round(lot_size / step) * step)
        return round(min(lot_size, symbol_info["volume_max"]), 2)

    def spread_ok(self, bid, ask):
        spread_pips = (ask - bid) / PIP_SIZE
        return spread_pips <= self.max_spread_pips
