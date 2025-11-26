from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas, auth, dependencies
from ..database import get_db

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.post("/register-company")
def register_company(company: schemas.CompanyCreate, db: Session = Depends(get_db), admin=Depends(dependencies.require_admin)):
    # 1. Check if email exists in USERS table
    if db.query(models.User).filter(models.User.email == company.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # 2. Check if Company Name exists
    if db.query(models.Company).filter(models.Company.name == company.name).first():
        raise HTTPException(status_code=400, detail="Company Name already taken")

    hashed_pwd = auth.get_password_hash(company.password)
    
    # 3. Create USER Entry (Unified Login)
    new_user = models.User(
        email=company.email,
        hashed_password=hashed_pwd,
        role="company" # Set role to company
    )
    db.add(new_user)
    db.flush() # This generates the new_user.id
    
    # 4. Create COMPANY PROFILE Entry (Linked to User)
    new_company = models.Company(
        user_id=new_user.id, # Link to the user above
        name=company.name,
        email=company.email,
        country=company.country
    )
    db.add(new_company)
    
    db.commit()
    return {"msg": "Company registered successfully in User and Company tables"}

from typing import List

@router.get("/companies", response_model=List[schemas.CompanyAdminList])
def get_all_companies(db: Session = Depends(get_db), admin=Depends(dependencies.require_admin)):
    # Fetch all companies
    companies = db.query(models.Company).all()
    
    # We need to combine data from Company table and User table
    result = []
    for comp in companies:
        # Access the linked user to get 'is_active' status
        is_active_status = comp.user.is_active if comp.user else False
        
        result.append({
            "id": comp.id,
            "name": comp.name,
            "email": comp.email,
            "country": comp.country,
            "location": comp.location,
            "is_active": is_active_status
        })
    return result

# 2. ENABLE / DISABLE COMPANY ACCESS
@router.put("/companies/{company_id}/status")
def change_company_status(
    company_id: int, 
    is_active: bool, # Pass true to enable, false to disable
    db: Session = Depends(get_db), 
    admin=Depends(dependencies.require_admin)
):
    # 1. Find the Company
    company = db.query(models.Company).filter(models.Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")
    
    # 2. Find the linked User account
    user = company.user
    if not user:
        raise HTTPException(status_code=404, detail="Linked User account not found")
        
    # 3. Update status
    user.is_active = is_active
    db.commit()
    
    status_msg = "activated" if is_active else "disabled"
    return {"msg": f"Company '{company.name}' has been {status_msg}."}


# --- Category Management (Admin) ---
@router.get('/categories', response_model=List[schemas.CategoryResponse])
def list_categories(db: Session = Depends(get_db), admin=Depends(dependencies.require_admin)):
    cats = db.query(models.Category).all()
    return cats


@router.post('/categories')
def create_category(cat: schemas.CategoryCreate, db: Session = Depends(get_db), admin=Depends(dependencies.require_admin)):
    if db.query(models.Category).filter(models.Category.name == cat.name).first():
        raise HTTPException(status_code=400, detail='Category already exists')
    new = models.Category(name=cat.name)
    db.add(new)
    db.commit()
    db.refresh(new)
    return {'msg': 'Category created', 'id': new.id}


@router.post('/categories/{category_id}/subcategories')
def create_subcategory(category_id: int, sub: schemas.SubCategoryCreate, db: Session = Depends(get_db), admin=Depends(dependencies.require_admin)):
    # ensure category exists
    category = db.query(models.Category).filter(models.Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail='Category not found')
    # duplicate name check within same category
    if db.query(models.SubCategory).filter(models.SubCategory.name == sub.name, models.SubCategory.category_id == category_id).first():
        raise HTTPException(status_code=400, detail='Subcategory already exists')
    new = models.SubCategory(name=sub.name, category_id=category_id)
    db.add(new)
    db.commit()
    db.refresh(new)
    return {'msg': 'Subcategory created', 'id': new.id}