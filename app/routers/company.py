from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas, dependencies
from ..database import get_db

router = APIRouter(prefix="/company", tags=["Company"])

@router.put("/profile")
def update_profile(
    profile: schemas.CompanyProfileUpdate, 
    db: Session = Depends(get_db), 
    current_user=Depends(dependencies.require_company)
):
    # FIX: Get the Company ID from the token, NOT the User ID
    company_id = current_user.get("company_id")
    
    # Query using the Company ID
    company = db.query(models.Company).filter(models.Company.id == company_id).first()
    
    if not company:
        raise HTTPException(status_code=404, detail="Company profile not found")

    company.location = profile.location
    company.logo_url = profile.logo_url
    company.description = profile.description
    db.commit()
    return {"msg": "Profile updated successfully"}

@router.post("/add-offer")
def add_offer(
    offer: schemas.OfferCreate, 
    db: Session = Depends(get_db), 
    current_user=Depends(dependencies.require_company)
):
    company_id = current_user.get("company_id")
    
    if not company_id:
        raise HTTPException(status_code=400, detail="Company ID missing from token")

    # 1. Create the Offer
    new_offer = models.Offer(
        company_id=company_id, # FIX: Use company_id
        title=offer.title,
        expiry_date=offer.expiry_date,
        category_id=offer.category_id,
        subcategory_id=offer.subcategory_id
    )
    db.add(new_offer)
    db.flush() 
    
    # 2. Add Multiple Images
    for img_url in offer.image_urls:
        db_img = models.OfferImage(offer_id=new_offer.id, image_url=img_url)
        db.add(db_img)
    
    db.commit()
    return {"msg": "Offer added successfully"}


@router.post("/add-offer-with-hotspots")
def add_offer_with_hotspots(
    offer: schemas.OfferCreateWithHotspots,
    db: Session = Depends(get_db),
    current_user=Depends(dependencies.require_company)
):
    """Create offer with main poster image and clickable hotspots for item details"""
    company_id = current_user.get("company_id")
    
    if not company_id:
        raise HTTPException(status_code=400, detail="Company ID missing from token")
    
    # Create the Offer
    new_offer = models.Offer(
        company_id=company_id,
        title=offer.title,
        description=offer.description,
        price=offer.price,
        expiry_date=offer.expiry_date,
        category_id=offer.category_id,
        subcategory_id=offer.subcategory_id,
        main_poster_url=offer.main_poster_url
    )
    db.add(new_offer)
    db.flush()
    
    # Add secondary images
    for img_url in offer.image_urls:
        db_img = models.OfferImage(offer_id=new_offer.id, image_url=img_url)
        db.add(db_img)
    
    # Add hotspots (clickable zones on main poster with item details)
    for hotspot in offer.hotspots:
        db_hotspot = models.OfferHotspot(
            offer_id=new_offer.id,
            x=hotspot.x,
            y=hotspot.y,
            width=hotspot.width,
            height=hotspot.height,
            item_name=hotspot.item_name,
            item_price=hotspot.item_price,
            item_image_url=hotspot.item_image_url,
            item_description=hotspot.item_description
        )
        db.add(db_hotspot)
    
    db.commit()
    db.refresh(new_offer)
    return {
        "msg": "Offer with hotspots created successfully",
        "offer_id": new_offer.id,
        "hotspots_count": len(offer.hotspots)
    }

@router.post("/add-reel")
def add_reel(
    title: str, 
    video_url: str, 
    db: Session = Depends(get_db), 
    current_user=Depends(dependencies.require_company)
):
    company_id = current_user.get("company_id")
    
    new_reel = models.Reel(
        company_id=company_id, # FIX: Use company_id
        title=title, 
        video_url=video_url
    )
    db.add(new_reel)
    db.commit()
    return {"msg": "Reel added"}