"""Offer detail endpoints for mobile/web app"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models
from ..database import get_db

router = APIRouter(prefix="/offers", tags=["Offers"])


@router.get("/{offer_id}/details")
def get_offer_details(offer_id: int, db: Session = Depends(get_db)):
    """Get offer with main poster, description, price, and clickable hotspots for mobile app"""
    offer = db.query(models.Offer).filter(models.Offer.id == offer_id).first()
    
    if not offer:
        raise HTTPException(status_code=404, detail="Offer not found")
    
    # Build response with hotspots (clickable zones on poster)
    return {
        "id": offer.id,
        "title": offer.title,
        "description": offer.description,
        "price": offer.price,
        "expiry_date": offer.expiry_date,
        "main_poster_url": offer.main_poster_url,
        "company": {
            "id": offer.company.id,
            "name": offer.company.name,
            "logo_url": offer.company.logo_url
        },
        # Hotspots: clickable areas on main poster that reveal item details
        "hotspots": [
            {
                "id": z.id,
                "x": z.x,
                "y": z.y,
                "width": z.width,
                "height": z.height,
                "item_name": z.item_name,
                "item_price": z.item_price,
                "item_image_url": z.item_image_url,
                "item_description": z.item_description
            }
            for z in offer.zones
        ],
        # Secondary images
        "images": [{"id": i.id, "url": i.image_url} for i in offer.images]
    }


@router.get("/")
def list_offers(
    category_id: int = None,
    company_id: int = None,
    db: Session = Depends(get_db)
):
    """List all offers with main details (no hotspots for list view)"""
    query = db.query(models.Offer)
    
    if category_id:
        query = query.filter(models.Offer.category_id == category_id)
    if company_id:
        query = query.filter(models.Offer.company_id == company_id)
    
    offers = query.all()
    
    return [
        {
            "id": o.id,
            "title": o.title,
            "price": o.price,
            "expiry_date": o.expiry_date,
            "main_poster_url": o.main_poster_url,
            "company_name": o.company.name,
            "company_logo": o.company.logo_url,
            "hotspots_count": len(o.zones)
        }
        for o in offers
    ]
