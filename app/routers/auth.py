from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas, auth
from ..database import get_db

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", response_model=schemas.Token)
def login(creds: schemas.LoginRequest, db: Session = Depends(get_db)):
    # 1. Look for user in USERS table
    user = db.query(models.User).filter(models.User.email == creds.email).first()
    
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")
        
    if not auth.verify_password(creds.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    # 2. Prepare Token Data
    token_data = {"sub": user.email, "role": user.role, "id": user.id}
    
    # If user is a company, we need their Company ID for the token (to add offers later)
    if user.role == "company":
        if user.company_profile:
            token_data["company_id"] = user.company_profile.id
        else:
            # Edge case: Role is company but no profile exists
            raise HTTPException(status_code=400, detail="Company profile missing")

    token = auth.create_access_token(data=token_data)
    return {"access_token": token, "token_type": "bearer", "role": user.role}