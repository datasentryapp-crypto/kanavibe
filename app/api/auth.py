from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import require_role, verify_token
from app.domain.auth.schemas import ForgotPasswordRequest, ResetPasswordRequest, UserCreateRequest, LoginRequest
from app.domain.auth.service import auth_service
from app.domain.users.schemas import ProfileUpdateRequest, UserProfileResponse, UserRole
from app.utils.response_util import create_response
from app.domain.auth.repository import auth_repository

router = APIRouter()

@router.get("/health")
async def health_check(user: dict = Depends(require_role(UserRole.TEACHER))):
    return create_response(success=True, message="Service is running. User role: " + user.get("role", "unknown"))

@router.post("/register")
async def register_user(user_data: UserCreateRequest, db: AsyncSession = Depends(get_db)):
    """
    Endpoint untuk mendaftarkan pengguna baru.
    """
    user = await auth_service.register_user(db, user_data)
    if not user:
        return create_response(success=False, message="Email already exists.", error_code="409", status_code=409)

    return create_response(
        success=True,
        message="Registration successful.",
        data={"id_user": str(user.id), "email": user.email, "full_name": user.full_name},
        status_code=201
    )

@router.post("/login")
async def login_for_access_token(form_data: LoginRequest, db: AsyncSession = Depends(get_db)):
    """
    Endpoint untuk login pengguna.
    """
    token = await auth_service.login_user(db, form_data)
    if not token:
        return create_response(success=False, message="Invalid email or password.", error_code="401", status_code=401)

    return create_response(success=True, message="Login successful.", data={"token": token, "token_type": "Bearer"})

@router.get("/me", response_model=UserProfileResponse)
async def get_current_user_profile(db: AsyncSession = Depends(get_db), payload: dict = Depends(verify_token)):
    """
    Mengambil profil pengguna yang sedang terautentikasi.
    """
    user_id = payload.get("user_id")
    user = await auth_repository.find_user_by_id(db, user_id)
    if not user:
        return create_response(success=False, message="User not found.", error_code="404", status_code=404)

    return create_response(
        success=True,
        message="User fetched",
        data={
            "email": user.email,
            "full_name": user.full_name,
            "avatar_url": user.avatar_url
        }
    )

@router.put("/me/update")
async def update_current_user_profile(
    update_data: ProfileUpdateRequest,
    db: AsyncSession = Depends(get_db),
    payload: dict = Depends(verify_token)
):
    """
    Memperbarui profil pengguna yang sedang terautentikasi.
    """
    user_id = payload.get("user_id")
    
    # cek apakah ada data yang akan diupdate
    if not any(update_data.model_dump().values()):
        return create_response(success=False, message="No update data provided.", status_code=400)

    await auth_repository.update_user_profile(db, user_id, update_data)

    return create_response(
        success=True,
        message="User updated successfully",
        data={}
    )

@router.post("/forgot-password")
async def forgot_password(
    request: ForgotPasswordRequest,
    db: AsyncSession = Depends(get_db)
):
    reset_token = await auth_service.request_password_reset(db, request.email)

    if reset_token:
        return create_response(
            success=True,
            message="Reset password email sent successfully",
            data={"reset_token": reset_token}
        )
    else:
        return create_response(
            success=True,
            message="If an account with this email exists, a reset link has been sent."
        )


@router.post("/reset-password")
async def reset_password(
    request: ResetPasswordRequest,
    token: str = Query(...),
    db: AsyncSession = Depends(get_db)
):
    success = await auth_service.reset_password(db, token, request)

    if not success:
        return create_response(
            success=False,
            message="Reset token is invalid or has expired.",
            error_code="INVALID_TOKEN",
            status_code=404
        )

    return create_response(success=True, message="Password updated successfully")