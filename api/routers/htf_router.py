"""
H4 Trend Bias router — SMC implementation.
"""

from fastapi import APIRouter, Depends
from api.auth import get_current_user
from api.schemas import HTFBiasData
from api.state import bot_state

router = APIRouter(prefix="/api/htf", tags=["htf"])

@router.get("", response_model=HTFBiasData)
async def get_htf_bias(_: str = Depends(get_current_user)) -> HTFBiasData:
    """Return the current H4 trend direction."""
    s = bot_state.snapshot()
    return HTFBiasData(
        bias=s.htf_bias,
        last_updated=s.last_cycle_at,
    )
