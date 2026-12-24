from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

from jwt.exceptions import InvalidTokenError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import decode_access_token
from app.db.database import get_db
from app.models.user import User, UserRole
from app.repositories import user_repository

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl=f"{settings.api_v1_prefix}/auth/login"
)

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:

    credentials_exception = HTTPException(
        status_code=401,
        detail="Invalid or expired access token",
        headers={
            "WWW-Authenticate": "Bearer"
        }
    )

    try:

        payload = decode_access_token(token)

        user_id = int(payload["sub"])

    except (
        InvalidTokenError,
        KeyError,
        ValueError,
        TypeError
    ):

        raise credentials_exception

    user = user_repository.find_by_id(
        db,
        user_id
    )

    if user is None or not user.is_active:
        raise credentials_exception

    return user

def require_roles(*allowed_roles: UserRole):

    def role_checker(
        current_user: User = Depends(
            get_current_user
        )
    ) -> User:

        if current_user.role not in allowed_roles:

            raise HTTPException(
                status_code=403,
                detail="Access denied"
            )

        return current_user

    return role_checker