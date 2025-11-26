from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

# --- Auth Schemas ---
class LoginRequest(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    role: str

# --- Company Schemas ---
class CompanyCreate(BaseModel):
    name: str
    email: str
    password: str
    country: str

class CompanyProfileUpdate(BaseModel):
    location: str
    logo_url: str
    description: Optional[str] = None

class CompanyResponse(BaseModel):
    id: int
    name: str
    location: Optional[str]
    logo_url: Optional[str]
    class Config:
        orm_mode = True

# --- Offer Schemas ---
class OfferImageCreate(BaseModel):
    image_url: str

class OfferCreate(BaseModel):
    title: str
    expiry_date: datetime
    category_id: int
    subcategory_id: Optional[int] = None
    image_urls: List[str] # List of image URLs
    description: Optional[str] = None
    price: Optional[str] = None
    main_poster_url: Optional[str] = None

# Hotspot schema (clickable zone on poster with item details)
class HotspotCreate(BaseModel):
    x: int
    y: int
    width: int
    height: int
    item_name: str
    item_price: Optional[str] = None
    item_image_url: Optional[str] = None
    item_description: Optional[str] = None

class HotspotResponse(BaseModel):
    id: int
    x: int
    y: int
    width: int
    height: int
    item_name: str
    item_price: Optional[str]
    item_image_url: Optional[str]
    item_description: Optional[str]
    class Config:
        orm_mode = True

# Enhanced offer schema
class OfferCreateWithHotspots(BaseModel):
    title: str
    description: Optional[str] = None
    price: Optional[str] = None
    expiry_date: datetime
    category_id: int
    subcategory_id: Optional[int] = None
    main_poster_url: Optional[str] = None
    image_urls: List[str] = []
    hotspots: List[HotspotCreate] = []  # Clickable zones on main poster
class OfferResponse(BaseModel):
    id: int
    title: str
    company: CompanyResponse
    expiry_date: datetime
    image_urls: List[str] = [] 
    
    # Custom validator to flatten image objects to URLs could be added here
    class Config:
        orm_mode = True

# --- Admin Management Schemas ---
class CompanyAdminList(BaseModel):
    id: int
    name: str
    email: str
    country: Optional[str]
    location: Optional[str]
    is_active: bool  # This comes from the User table
    
    class Config:
        orm_mode = True

# --- Category Schemas (Admin) ---
class CategoryCreate(BaseModel):
    name: str

class SubCategoryCreate(BaseModel):
    name: str
    category_id: int

class SubCategoryResponse(BaseModel):
    id: int
    name: str
    class Config:
        orm_mode = True

class CategoryResponse(BaseModel):
    id: int
    name: str
    subcategories: List[SubCategoryResponse] = []
    class Config:
        orm_mode = True