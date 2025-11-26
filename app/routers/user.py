from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/offers", response_model=List[schemas.OfferResponse])
def get_offers(
    category_id: Optional[int] = None, 
    company_id: Optional[int] = None, 
    db: Session = Depends(get_db)
):
    query = db.query(models.Offer)
    if category_id:
        query = query.filter(models.Offer.category_id == category_id)
    if company_id:
        query = query.filter(models.Offer.company_id == company_id)
    
    offers = query.all()
    
    # Manual mapping to schema for simplicity (or use Pydantic ORM mode fully)
    result = []
    for o in offers:
        imgs = [i.image_url for i in o.images]
        result.append({
            "id": o.id,
            "title": o.title,
            "expiry_date": o.expiry_date,
            "company": o.company,
            "image_urls": imgs
        })
    return result