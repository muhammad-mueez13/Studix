from fastapi import APIRouter, Depends
from app.deps import get_current_user
from app.models import User

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

@router.get("")
def dashboard(user: User = Depends(get_current_user)):
    return {
        "profile": {"name": user.name, "education": user.education, "school": user.school, "field": user.field},
        "subjects": user.subjects or [],
        "onboarded": user.onboarded,
        "message": "Dashboard profile data loaded."
    }
