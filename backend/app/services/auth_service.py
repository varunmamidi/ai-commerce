from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)
from app.models.user import User, UserRole
from app.repositories import user_repository
from app.schemas.auth import RegisterRequest

def register_user(
    db: Session,
    request: RegisterRequest
) -> User:

    email = request.email.lower()

    existing_user = user_repository.find_by_email(
        db,
        email
    )

    if existing_user:
        raise ConflictException(
            "Email already registered"
        )

    user = User(
        name=request.name.strip(),
        email=email,
        password_hash=hash_password(
            request.password
        ),
        role=UserRole.CUSTOMER
    )

    try:

        user_repository.save(db, user)

        db.commit()
        db.refresh(user)

    except IntegrityError as exc:

        db.rollback()

        raise ConflictException(
            "Unable to register user. Email may already exist"
        ) from exc

    return user

def login_user(
    db: Session,
    email: str,
    password: str
) -> dict:

    user = user_repository.find_by_email(
        db,
        email.lower().strip()
    )

    if (
        user is None
        or not verify_password(
            password,
            user.password_hash
        )
        or not user.is_active
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid credentials or inactive account",
            headers={
                "WWW-Authenticate": "Bearer"
            }
        )

    token = create_access_token(
        user_id=user.id,
        role=user.role.value
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }