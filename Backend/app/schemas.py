from pydantic import BaseModel, EmailStr, Field, field_validator, ConfigDict
from typing import Any

SPECIAL = set('!@#$%^&*(),.?":{}|<>_-+=[]\\/~`')

def validate_password(value: str) -> str:
    if len(value) < 8 or len(value) > 128:
        raise ValueError("Password must be between 8 and 128 characters.")
    if not any(c.isupper() for c in value):
        raise ValueError("Password must include at least one uppercase letter.")
    if not any(c.islower() for c in value):
        raise ValueError("Password must include at least one lowercase letter.")
    if not any(c.isdigit() for c in value):
        raise ValueError("Password must include at least one number.")
    if not any(c in SPECIAL for c in value):
        raise ValueError("Password must include at least one special character.")
    return value

class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    age: int = Field(ge=8, le=100)
    education: str = Field(min_length=2, max_length=40)
    school: str | None = Field(default=None, max_length=120)
    email: EmailStr
    password: str

    @field_validator("name")
    @classmethod
    def clean_name(cls, v):
        v = " ".join(v.split())
        if not v or any(ch.isdigit() for ch in v):
            raise ValueError("Enter a valid name.")
        return v

    @field_validator("password")
    @classmethod
    def strong_password(cls, v):
        return validate_password(v)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v):
        return str(v).lower().strip()

class LoginIn(BaseModel):
    email: EmailStr
    password: str

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v): return str(v).lower().strip()

class UserOut(BaseModel):
    id: int
    name: str
    age: int
    education: str
    school: str | None
    email: EmailStr
    field: str
    subjects: list[str]
    onboarded: bool
    model_config = ConfigDict(from_attributes=True)

class AuthOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut

class ProfileUpdateIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    age: int = Field(ge=8, le=100)
    education: str = Field(min_length=2, max_length=40)
    school: str | None = Field(default=None, max_length=120)

    @field_validator("name")
    @classmethod
    def clean_name(cls, v):
        v = " ".join(v.split())
        if not v or any(ch.isdigit() for ch in v): raise ValueError("Enter a valid name.")
        return v

class OnboardingIn(BaseModel):
    field: str = Field(min_length=2, max_length=500)
    subjects: list[str] = Field(min_length=1, max_length=80)

    @field_validator("subjects")
    @classmethod
    def clean_subjects(cls, values):
        cleaned, seen = [], set()
        for value in values:
            v = " ".join(str(value).split()).strip()
            if not v or len(v) > 80: raise ValueError("Each subject must contain 1–80 characters.")
            if v.casefold() not in seen:
                cleaned.append(v); seen.add(v.casefold())
        if not cleaned: raise ValueError("Select at least one subject.")
        return cleaned

class ChangePasswordIn(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str

    @field_validator("new_password")
    @classmethod
    def strong_password(cls, v): return validate_password(v)

class ForgotPasswordIn(BaseModel):
    email: EmailStr

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v): return str(v).lower().strip()

class ResetPasswordIn(BaseModel):
    token: str = Field(min_length=32, max_length=256)
    new_password: str

    @field_validator("new_password")
    @classmethod
    def strong_password(cls, v): return validate_password(v)

class MentorIn(BaseModel):
    message: str = Field(min_length=1, max_length=12000)
    history: list[dict[str, Any]] = Field(default_factory=list, max_length=20)

class QuizIn(BaseModel):
    topic: str = Field(min_length=2, max_length=200)
    count: int = Field(default=5, ge=3, le=15)
    level: str = Field(default="beginner", max_length=30)

class VisualizeIn(BaseModel):
    topic: str = Field(min_length=2, max_length=200)
    level: str = Field(default="beginner", max_length=30)

class PlannerIn(BaseModel):
    subjects: list[str] = Field(min_length=1, max_length=40)
    days: list[int] = Field(min_length=1, max_length=7)
    hours_per_day: float = Field(default=2, ge=0.5, le=12)
    weak_subjects: list[str] = Field(default_factory=list, max_length=40)

    @field_validator("days")
    @classmethod
    def valid_days(cls, v):
        if any(x < 0 or x > 6 for x in v): raise ValueError("Day indices must be between 0 and 6.")
        return sorted(set(v))
