"""
Settings router — SMC implementation.
"""

from fastapi import APIRouter, Depends
from api.auth import get_current_user
from api.state import bot_state
from api.schemas import BotSettingsResponse, BotSettingsUpdate

router = APIRouter(prefix="/api/settings", tags=["settings"])

@router.get("", response_model=BotSettingsResponse)
async def get_settings(_: str = Depends(get_current_user)) -> BotSettingsResponse:
    """Get current bot settings."""
    # Note: In a real app, these would come from a DB or config file.
    # For now, we'll return defaults or values from bot_state if available.
    import config
    return BotSettingsResponse(
        risk_percent=config.RISK_PERCENT_PER_TRADE,
        london_session_start=config.LONDON_SESSION_START,
        london_session_end=config.LONDON_SESSION_END,
        newyork_session_start=config.NEWYORK_SESSION_START,
        newyork_session_end=config.NEWYORK_SESSION_END,
        max_daily_drawdown_percent=config.MAX_DAILY_DRAWDOWN_PERCENT,
        news_blackout_minutes=config.NEWS_FILTER_WINDOW_MINUTES,
        lookback_period=100,  # Default SMC lookback
        fvg_min_size=0.5,     # Default FVG size
    )

@router.patch("", response_model=BotSettingsResponse)
async def update_settings(
    body: BotSettingsUpdate,
    _: str = Depends(get_current_user),
) -> BotSettingsResponse:
    """Update bot settings (Mock implementation for now)."""
    # In a full implementation, this would update config.py or a DB.
    # For this migration, we'll just return the updated body merged with defaults.
    import config
    return BotSettingsResponse(
        risk_percent=body.risk_percent if body.risk_percent is not None else config.RISK_PERCENT_PER_TRADE,
        london_session_start=body.london_session_start if body.london_session_start is not None else config.LONDON_SESSION_START,
        london_session_end=body.london_session_end if body.london_session_end is not None else config.LONDON_SESSION_END,
        newyork_session_start=body.newyork_session_start if body.newyork_session_start is not None else config.NEWYORK_SESSION_START,
        newyork_session_end=body.newyork_session_end if body.newyork_session_end is not None else config.NEWYORK_SESSION_END,
        max_daily_drawdown_percent=body.max_daily_drawdown_percent if body.max_daily_drawdown_percent is not None else config.MAX_DAILY_DRAWDOWN_PERCENT,
        news_blackout_minutes=body.news_blackout_minutes if body.news_blackout_minutes is not None else config.NEWS_FILTER_WINDOW_MINUTES,
        lookback_period=body.lookback_period if body.lookback_period is not None else 100,
        fvg_min_size=body.fvg_min_size if body.fvg_min_size is not None else 0.5,
    )
