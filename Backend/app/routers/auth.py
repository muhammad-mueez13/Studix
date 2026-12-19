from datetime import datetime, timedelta, timezone
import hashlib, secrets
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.database import get_db
from app.models import User, PasswordResetToken
from app.schemas import RegisterIn, LoginIn, AuthOut, UserOut, ProfileUpdateIn, OnboardingIn, ChangePasswordIn, ForgotPasswordIn, ResetPasswordIn
from app.security import hash_password, verify_password, create_access_token
from app.deps import get_current_user
from app.config import settings
from app.services.emailer import send_reset_email

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

def auth_result(user: User):
    return {"access_token": create_access_token(user.id), "token_type": "bearer", "user": UserOut.model_validate(user)}

@router.post("/register", response_model=AuthOut, status_code=201)
def register(payload: RegisterIn, db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.email == payload.email)):
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    try:
        user = User(name=payload.name, age=payload.age, education=payload.education,
                    school=payload.school.strip() if payload.school else None,
                    email=payload.email, password_hash=hash_password(payload.password))
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    db.add(user); db.commit(); db.refresh(user)
    return auth_result(user)

@router.post("/login", response_model=AuthOut)
def login(payload: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email))
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password.")
    return auth_result(user)

@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user

@router.patch("/me", response_model=UserOut)
def update_me(payload: ProfileUpdateIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user.name = payload.name
    user.age = payload.age
    user.education = payload.education
    user.school = payload.school.strip() if payload.school else None
    db.commit(); db.refresh(user)
    return user

@router.get("/onboarding")
def get_onboarding(user: User = Depends(get_current_user)):
    return {"field": user.field, "subjects": user.subjects or [], "onboarded": user.onboarded}

@router.post("/onboarding")
def save_onboarding(payload: OnboardingIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    fields = ", ".join(dict.fromkeys(x.strip() for x in payload.field.split(",") if x.strip()))
    if not fields:
        raise HTTPException(status_code=422, detail="Select at least one field of study.")
    user.field = fields
    user.subjects = payload.subjects
    user.onboarded = True
    db.commit(); db.refresh(user)
    return {"field": user.field, "subjects": user.subjects, "onboarded": user.onboarded}

@router.post("/change-password")
def change_password(payload: ChangePasswordIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not verify_password(payload.current_password, user.password_hash):
        raise HTTPException(status_code=400, detail="Current password is incorrect.")
    if payload.current_password == payload.new_password:
        raise HTTPException(status_code=422, detail="New password must be different from current password.")
    try:
        user.password_hash = hash_password(payload.new_password)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    db.commit()
    return {"message": "Password updated successfully."}

@router.post("/forgot-password")
def forgot_password(payload: ForgotPasswordIn, db: Session = Depends(get_db)):
    # Always return the same public response to prevent account enumeration.
    generic = {"message": "If an account exists for this email, password reset instructions will be sent."}
    user = db.scalar(select(User).where(User.email == payload.email))
    if not user:
        return generic
    raw = secrets.token_urlsafe(40)
    token_hash = hashlib.sha256(raw.encode()).hexdigest()
    expires = datetime.now(timezone.utc) + timedelta(minutes=settings.reset_token_expire_minutes)
    db.query(PasswordResetToken).filter(PasswordResetToken.user_id == user.id, PasswordResetToken.used == False).update({"used": True})
    db.add(PasswordResetToken(user_id=user.id, token_hash=token_hash, expires_at=expires))
    db.commit()
    try:
        sent = send_reset_email(user.email, raw)
    except Exception:
        sent = False
    return generic

@router.post("/reset-password")
def reset_password(payload: ResetPasswordIn, db: Session = Depends(get_db)):
    token_hash = hashlib.sha256(payload.token.encode()).hexdigest()
    record = db.scalar(select(PasswordResetToken).where(PasswordResetToken.token_hash == token_hash))
    if not record or record.used:
        raise HTTPException(status_code=400, detail="Reset link is invalid or has already been used.")
    expires = record.expires_at
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    if expires < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Reset link has expired. Request a new one.")
    try:
        record.user.password_hash = hash_password(payload.new_password)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    record.used = True
    db.query(PasswordResetToken).filter(PasswordResetToken.user_id == record.user_id, PasswordResetToken.id != record.id).update({"used": True})
    db.commit()
    return {"message": "Password reset successfully. You can now log in."}
