from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base

# 1. USERS (Unified Login Table)
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(100), unique=True, index=True)
    hashed_password = Column(String(255))
    role = Column(String(20), default="user") # 'admin', 'company', 'user'
    is_active = Column(Boolean, default=True)
    
    wishlist = relationship("Wishlist", back_populates="user")
    # Link user to company profile (if they are a company)
    company_profile = relationship("Company", back_populates="user", uselist=False)

# 2. COMPANIES (Profile Details Only)
class Company(Base):
    __tablename__ = "companies"
    id = Column(Integer, primary_key=True, index=True)
    
    # LINK TO USER TABLE
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    
    name = Column(String(100), unique=True, index=True)
    email = Column(String(100)) # Contact email (can be same as login email)
    
    # Profile Details
    logo_url = Column(String(255), nullable=True)
    location = Column(String(100), nullable=True)
    country = Column(String(50), nullable=True)
    description = Column(Text, nullable=True)
    
    user = relationship("User", back_populates="company_profile")
    offers = relationship("Offer", back_populates="company")
    reels = relationship("Reel", back_populates="company")

# ... (Keep Category, SubCategory, Offer, OfferImage, Reel, Wishlist the same as before)
class Category(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True)
    subcategories = relationship("SubCategory", back_populates="category")
    offers = relationship("Offer", back_populates="category")

class SubCategory(Base):
    __tablename__ = "subcategories"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50))
    category_id = Column(Integer, ForeignKey("categories.id"))
    category = relationship("Category", back_populates="subcategories")

class Offer(Base):
    __tablename__ = "offers"
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"))
    title = Column(String(255))
    expiry_date = Column(DateTime)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    category_id = Column(Integer, ForeignKey("categories.id"))
    subcategory_id = Column(Integer, ForeignKey("subcategories.id"), nullable=True)
    company = relationship("Company", back_populates="offers")
    category = relationship("Category", back_populates="offers")
    images = relationship("OfferImage", back_populates="offer")
    wishlisted_by = relationship("Wishlist", back_populates="offer")
    
    # New fields for enhanced image structure
    description = Column(Text, nullable=True)
    price = Column(String(100), nullable=True)
    main_poster_url = Column(String(500), nullable=True)
    zones = relationship("OfferHotspot", back_populates="offer", cascade="all, delete-orphan")

class OfferImage(Base):
    __tablename__ = "offer_images"
    id = Column(Integer, primary_key=True, index=True)
    offer_id = Column(Integer, ForeignKey("offers.id"))
    image_url = Column(String(500))
    offer = relationship("Offer", back_populates="images")

# Clickable hotspots on offer main poster
class OfferHotspot(Base):
    __tablename__ = "offer_hotspots"
    id = Column(Integer, primary_key=True, index=True)
    offer_id = Column(Integer, ForeignKey("offers.id"))
    
    # Zone coordinates (clickable area on poster)
    x = Column(Integer)  # top-left x coordinate
    y = Column(Integer)  # top-left y coordinate
    width = Column(Integer)  # zone width
    height = Column(Integer)  # zone height
    
    # Item details for this zone
    item_name = Column(String(255))
    item_price = Column(String(100), nullable=True)
    item_image_url = Column(String(500), nullable=True)
    item_description = Column(Text, nullable=True)
    
    offer = relationship("Offer", back_populates="zones")

class Reel(Base):
    __tablename__ = "reels"
    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"))
    title = Column(String(100))
    video_url = Column(String(500))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    company = relationship("Company", back_populates="reels")

class Wishlist(Base):
    __tablename__ = "wishlist"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    offer_id = Column(Integer, ForeignKey("offers.id"))
    user = relationship("User", back_populates="wishlist")
    offer = relationship("Offer", back_populates="wishlisted_by")