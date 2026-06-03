"""
Signal router — SMC implementation.
"""

from datetime import datetime
from fastapi import APIRouter, Depends, Query
from typing import List
from api.auth import get_current_user
from api.schemas import SignalData, SignalHistoryItem
from api.state import bot_state

router = APIRouter(prefix="/api/signal", tags=["signal"])

@router.get("", response_model=SignalData)
async def get_signal(_: str = Depends(get_current_user)) -> SignalData:
    """Return the most recent signal and all SMC indicator values."""
    s = bot_state.snapshot()

    history = [
        SignalHistoryItem(
            signal=item["signal"],
            signal_type=item.get("signal_type"),
            timestamp=datetime.fromisoformat(item["timestamp"]),
        )
        for item in s.signal_history
    ]

    return SignalData(
        signal=s.signal,
        signal_type=s.signal_type,
        structure=s.structure,
        order_block=s.order_block,
        fvg=s.fvg,
        liquidity_sweep=s.liquidity_sweep,
        rsi=s.rsi,
        htf_bias=s.htf_bias,
        timestamp=s.last_cycle_at,
        history=history,
    )

@router.get("/history", response_model=List[SignalHistoryItem])
async def get_signal_history(
    limit: int = Query(default=10, ge=1, le=50),
    _: str = Depends(get_current_user),
) -> List[SignalHistoryItem]:
    """Return the last N signals (newest first)."""
    s = bot_state.snapshot()
    items = s.signal_history[:limit]
    return [
        SignalHistoryItem(
            signal=item["signal"],
            signal_type=item.get("signal_type"),
            timestamp=datetime.fromisoformat(item["timestamp"]),
        )
        for item in items
    ]
