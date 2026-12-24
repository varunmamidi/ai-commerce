from fastapi import APIRouter, Depends

from app.dependencies.auth import (
    get_current_user,
    require_roles
)
from app.models.user import User, UserRole
from app.schemas.auth import UserResponse

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.get(
    "/me",
    response_model=UserResponse
)
def get_my_profile(
    current_user: User = Depends(
        get_current_user
    )
):

    return current_user

@router.get("/admin-check")
def admin_check(
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    )
):

    return {
        "message": "Admin access granted"
    }

@router.get("/seller-check")
def seller_check(
    current_user: User = Depends(
        require_roles(
            UserRole.SELLER,
            UserRole.ADMIN
        )
    )
):

    return {
        "message": "Seller access granted"
    }