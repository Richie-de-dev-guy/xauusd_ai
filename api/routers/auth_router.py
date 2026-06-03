"""
Authentication router.

POST /api/auth/login  — accepts username + password, returns JWT.
"""

from fastapi import APIRouter, HTTPException, Request, status

from api.auth import authenticate_single_user, create_access_token
from api.schemas import TokenResponse

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
async def login(request: Request) -> TokenResponse:
    username = None
    password = None

    try:
        body = await request.json()
        username = body.get("username")
        password = body.get("password")
    except ValueError:
        form = await request.form()
        username = form.get("username")
        password = form.get("password")

    if not username or not password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username and password are required",
        )

    if not authenticate_single_user(username, password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token(data={"sub": username})
    return TokenResponse(access_token=token)
