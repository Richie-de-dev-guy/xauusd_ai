"""
Lot size router — SMC implementation.
"""

import os
import sys
from fastapi import APIRouter, Depends
from api.auth import get_current_user
from api.schemas import LotCalcData, LotCalcRequest
from api.state import bot_state

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

try:
    import config as _config
    _DEFAULT_RISK_PCT      = _config.RISK_PERCENT_PER_TRADE
    _DEFAULT_CONTRACT_SIZE = 100.0
    _VOLUME_MIN            = 0.01
    _VOLUME_MAX            = 500.0
    _VOLUME_STEP           = 0.01
except Exception:
    _DEFAULT_RISK_PCT      = 1.0
    _DEFAULT_CONTRACT_SIZE = 100.0
    _VOLUME_MIN            = 0.01
    _VOLUME_MAX            = 500.0
    _VOLUME_STEP           = 0.01

router = APIRouter(prefix="/api/lotsize", tags=["lotsize"])

def _calculate(
    balance: float,
    risk_pct: float,
    sl_distance: float,
    spread: float,
    contract_size: float = _DEFAULT_CONTRACT_SIZE,
) -> LotCalcData:
    """Pure calculation for SMC lot sizing."""
    risk_amount = round(balance * risk_pct / 100, 2)
    total_sl_distance = sl_distance + spread

    if total_sl_distance > 0 and contract_size > 0:
        raw_lot = risk_amount / (total_sl_distance * contract_size)
    else:
        raw_lot = _VOLUME_MIN

    rounded = max(_VOLUME_MIN, round(raw_lot / _VOLUME_STEP) * _VOLUME_STEP)
    rounded = min(rounded, _VOLUME_MAX)

    return LotCalcData(
        balance=balance,
        risk_pct=risk_pct,
        risk_amount=risk_amount,
        spread=spread,
        sl_distance=total_sl_distance,
        contract_size=contract_size,
        calculated_lot=round(raw_lot, 4),
        rounded_lot=round(rounded, 2),
    )

@router.get("", response_model=LotCalcData)
async def get_live_lotsize(_: str = Depends(get_current_user)) -> LotCalcData:
    s = bot_state.snapshot()
    return _calculate(
        balance=s.balance or 0.0,
        risk_pct=_DEFAULT_RISK_PCT,
        sl_distance=s.sl_distance or 1.5, # Fallback to 1.5 points if unknown
        spread=s.spread or 0.0,
    )

@router.post("/calculate", response_model=LotCalcData)
async def calculate_lotsize(
    body: LotCalcRequest,
    _: str = Depends(get_current_user),
) -> LotCalcData:
    s = bot_state.snapshot()
    balance = body.balance if body.balance is not None else (s.balance or 0.0)
    risk_pct = body.risk_pct if body.risk_pct is not None else _DEFAULT_RISK_PCT
    sl_dist = body.sl_distance if body.sl_distance is not None else (s.sl_distance or 1.5)
    spread = body.spread if body.spread is not None else (s.spread or 0.0)

    return _calculate(
        balance=balance,
        risk_pct=risk_pct,
        sl_distance=sl_dist,
        spread=spread,
    )
