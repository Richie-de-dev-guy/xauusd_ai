"""
Pydantic schemas — API request/response contracts.
"""

from __future__ import annotations
from datetime import datetime
from typing import Optional, List, Any
from pydantic import BaseModel


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------

class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------------------------------------------------------------------------
# Price
# ---------------------------------------------------------------------------

class PriceData(BaseModel):
    bid: float
    ask: float
    spread: float
    timestamp: datetime


# ---------------------------------------------------------------------------
# Signal (SMC Updated)
# ---------------------------------------------------------------------------

class SignalData(BaseModel):
    signal: str
    signal_type: Optional[str]
    structure: Optional[str]
    order_block: bool
    fvg: bool
    liquidity_sweep: bool
    rsi: float
    htf_bias: str
    timestamp: Optional[datetime]
    history: List[SignalHistoryItem] = []


class SignalHistoryItem(BaseModel):
    signal: str
    signal_type: Optional[str]
    timestamp: datetime


# ---------------------------------------------------------------------------
# Positions
# ---------------------------------------------------------------------------

class PositionData(BaseModel):
    ticket: int
    symbol: str
    direction: str
    volume: float
    open_price: float
    current_price: float
    sl: float
    tp: float
    floating_pnl: float
    r_multiple: float
    sl_distance: float
    tp_progress_pct: float
    hold_duration_seconds: int
    signal_type: Optional[str]
    open_time: datetime


# ---------------------------------------------------------------------------
# Account
# ---------------------------------------------------------------------------

class AccountData(BaseModel):
    balance: float
    equity: float
    margin: float
    free_margin: float
    leverage: int
    daily_start_balance: float
    daily_drawdown_pct: float
    max_daily_risk_usd: float


# ---------------------------------------------------------------------------
# News
# ---------------------------------------------------------------------------

class NewsEventData(BaseModel):
    title: Optional[str]
    scheduled_utc: Optional[datetime]
    countdown_seconds: Optional[int]
    impact: str = "High"
    currency: str = "USD"
    is_blackout_active: bool
    resumes_at: Optional[datetime]


# ---------------------------------------------------------------------------
# Lot Size Calculator
# ---------------------------------------------------------------------------

class LotCalcData(BaseModel):
    balance: float
    risk_pct: float
    risk_amount: float
    spread: float
    sl_distance: float
    contract_size: float
    calculated_lot: float
    rounded_lot: float


class LotCalcRequest(BaseModel):
    balance: Optional[float] = None
    risk_pct: Optional[float] = None
    sl_distance: Optional[float] = None
    spread: Optional[float] = None


# ---------------------------------------------------------------------------
# Equity Curve
# ---------------------------------------------------------------------------

class EquityPoint(BaseModel):
    timestamp: datetime
    balance: float
    equity: float
    daily_drawdown_pct: float

    class Config:
        from_attributes = True


# ---------------------------------------------------------------------------
# H4 Trend Bias
# ---------------------------------------------------------------------------

class HTFBiasData(BaseModel):
    bias: str
    last_updated: Optional[datetime]


# ---------------------------------------------------------------------------
# Bot Status
# ---------------------------------------------------------------------------

class BotStatusData(BaseModel):
    status: str
    mt5_connected: bool
    is_halted: bool
    halt_reason: Optional[str]
    last_cycle_at: Optional[datetime]
    last_cycle_error: Optional[str]


# ---------------------------------------------------------------------------
# WebSocket envelope
# ---------------------------------------------------------------------------

class WSMessage(BaseModel):
    type: str
    data: Any
    timestamp: datetime


# ---------------------------------------------------------------------------
# Bot Settings (SMC Updated)
# ---------------------------------------------------------------------------

class BotSettingsResponse(BaseModel):
    risk_percent: float
    london_session_start: int
    london_session_end: int
    newyork_session_start: int
    newyork_session_end: int
    max_daily_drawdown_percent: float
    news_blackout_minutes: int
    lookback_period: int
    fvg_min_size: float


class BotSettingsUpdate(BaseModel):
    risk_percent: Optional[float] = None
    london_session_start: Optional[int] = None
    london_session_end: Optional[int] = None
    newyork_session_start: Optional[int] = None
    newyork_session_end: Optional[int] = None
    max_daily_drawdown_percent: Optional[float] = None
    news_blackout_minutes: Optional[int] = None
    lookback_period: Optional[int] = None
    fvg_min_size: Optional[float] = None


# ---------------------------------------------------------------------------
# Trade Journal
# ---------------------------------------------------------------------------

class TradeRead(BaseModel):
    id: int
    ticket: int
    symbol: str
    direction: str
    signal_type: Optional[str]
    h4_bias: Optional[str]
    session: Optional[str]
    news_active: bool
    entry_price: float
    sl: float
    tp: float
    exit_price: Optional[float]
    volume: float
    open_time: datetime
    close_time: Optional[datetime]
    outcome: Optional[str]
    pnl_usd: Optional[float]
    r_multiple: Optional[float]
    close_reason: Optional[str]

    class Config:
        from_attributes = True


class MonthlyDataItem(BaseModel):
    month: str
    trades: int
    pnl: float


class AnalyticsResponse(BaseModel):
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    total_pnl: float
    avg_win: float
    avg_loss: float
    profit_factor: float
    monthly_data: List[MonthlyDataItem]
    session_stats: dict


# ---------------------------------------------------------------------------
# Subscribers + Signal Queue
# ---------------------------------------------------------------------------

class SubscriberCreate(BaseModel):
    name: str
    email: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    plan: str = "TELEGRAM"
    notes: Optional[str] = None


class SubscriberUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    plan: Optional[str] = None
    is_active: Optional[bool] = None
    notes: Optional[str] = None


class SubscriberRead(BaseModel):
    id: int
    name: str
    email: Optional[str]
    telegram_chat_id: Optional[str]
    api_key: Optional[str]
    plan: str
    is_active: bool
    created_at: datetime
    notes: Optional[str]

    class Config:
        from_attributes = True


class SignalQueueItemRead(BaseModel):
    id: int
    subscriber_id: int
    signal: str
    signal_type: Optional[str]
    symbol: str
    entry_price: float
    sl: float
    tp: float
    lot_size: Optional[float]
    htf_bias: Optional[str]
    created_at: datetime
    acknowledged_at: Optional[datetime]

    class Config:
        from_attributes = True


# ---------------------------------------------------------------------------
# User / Account
# ---------------------------------------------------------------------------

class UserResponse(BaseModel):
    username: str
    telegram_chat_id: Optional[str] = None
    created_at: datetime


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str


class UpdateTelegramRequest(BaseModel):
    telegram_chat_id: Optional[str] = None
