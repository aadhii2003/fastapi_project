# Offer with Clickable Hotspots - API Documentation

## Overview
This API supports enhanced offer images with a main poster that has clickable zones (hotspots). When a user clicks on a hotspot on the main poster, they see detailed information about that specific item, including a separate image, price, and description.

## Database Schema

### Main Tables

#### `offers` table (enhanced)
```sql
- id (PK)
- company_id (FK)
- title (string) - Offer name
- description (text, nullable) - Offer description
- price (string, nullable) - Overall offer price
- expiry_date (datetime) - When offer expires
- main_poster_url (string, nullable) - URL to main poster image (shows all items)
- category_id, subcategory_id (FK)
- created_at (datetime)
```

#### `offer_hotspots` table (NEW)
```sql
- id (PK)
- offer_id (FK to offers)
- x, y (int) - Top-left coordinates of clickable zone on poster
- width, height (int) - Dimensions of clickable zone
- item_name (string) - Name of item at this hotspot
- item_price (string, nullable) - Individual item price
- item_image_url (string, nullable) - Detailed image of this item
- item_description (text, nullable) - Extra details about this item
```

#### `offer_images` table (existing, unchanged)
```sql
- id (PK)
- offer_id (FK)
- image_url (string)
```

## API Endpoints

### 1. Create Offer with Hotspots (Company)
**POST** `/company/add-offer-with-hotspots`

**Headers:** 
- `Authorization: Bearer <token>` (company role required)

**Request Body:**
```json
{
  "title": "Summer Collection 2024",
  "description": "All items available now",
  "price": "$50 - $200",
  "expiry_date": "2024-12-31T23:59:59",
  "category_id": 1,
  "subcategory_id": 5,
  "main_poster_url": "https://example.com/poster.jpg",
  "image_urls": [
    "https://example.com/detail1.jpg",
    "https://example.com/detail2.jpg"
  ],
  "hotspots": [
    {
      "x": 50,
      "y": 100,
      "width": 150,
      "height": 200,
      "item_name": "Red Shirt",
      "item_price": "$49.99",
      "item_image_url": "https://example.com/shirt.jpg",
      "item_description": "Premium cotton red shirt. Available in S, M, L, XL"
    },
    {
      "x": 250,
      "y": 150,
      "width": 150,
      "height": 150,
      "item_name": "Blue Jeans",
      "item_price": "$79.99",
      "item_image_url": "https://example.com/jeans.jpg",
      "item_description": "Classic blue denim. Skinny fit. Waist sizes 28-40"
    }
  ]
}
```

**Response:**
```json
{
  "msg": "Offer with hotspots created successfully",
  "offer_id": 42,
  "hotspots_count": 2
}
```

### 2. Get Offer Details with Hotspots (Mobile App)
**GET** `/offers/{offer_id}/details`

**Response:**
```json
{
  "id": 42,
  "title": "Summer Collection 2024",
  "description": "All items available now",
  "price": "$50 - $200",
  "expiry_date": "2024-12-31T23:59:59",
  "main_poster_url": "https://example.com/poster.jpg",
  "company": {
    "id": 3,
    "name": "Fashion Plus",
    "logo_url": "https://example.com/logo.png"
  },
  "hotspots": [
    {
      "id": 101,
      "x": 50,
      "y": 100,
      "width": 150,
      "height": 200,
      "item_name": "Red Shirt",
      "item_price": "$49.99",
      "item_image_url": "https://example.com/shirt.jpg",
      "item_description": "Premium cotton red shirt. Available in S, M, L, XL"
    },
    {
      "id": 102,
      "x": 250,
      "y": 150,
      "width": 150,
      "height": 150,
      "item_name": "Blue Jeans",
      "item_price": "$79.99",
      "item_image_url": "https://example.com/jeans.jpg",
      "item_description": "Classic blue denim. Skinny fit. Waist sizes 28-40"
    }
  ],
  "images": [
    {
      "id": 1,
      "url": "https://example.com/detail1.jpg"
    },
    {
      "id": 2,
      "url": "https://example.com/detail2.jpg"
    }
  ]
}
```

### 3. List Offers (Mobile App - List View)
**GET** `/offers/?category_id={id}&company_id={id}`

**Response:**
```json
[
  {
    "id": 42,
    "title": "Summer Collection 2024",
    "price": "$50 - $200",
    "expiry_date": "2024-12-31T23:59:59",
    "main_poster_url": "https://example.com/poster.jpg",
    "company_name": "Fashion Plus",
    "company_logo": "https://example.com/logo.png",
    "hotspots_count": 2
  }
]
```

## Mobile App Flow

### Step 1: Display Offer List
1. Call `GET /offers/?category_id=1` to get list of offers
2. Show main poster image with offer title and price
3. Show "View Details" button

### Step 2: Display Offer Details
1. User clicks on offer
2. Call `GET /offers/{offer_id}/details`
3. Display main poster image as background
4. Draw clickable zones (rectangles) at `(x, y)` with size `(width, height)`

### Step 3: Handle Zone Click
1. User clicks on a hotspot zone
2. Show modal/popup with:
   - Item name (`item_name`)
   - Item price (`item_price`)
   - Item image (`item_image_url`)
   - Item description (`item_description`)

## Example Frontend Integration (JavaScript/React)

```javascript
// Get offer details
const offer = await fetch(`/offers/42/details`).then(r => r.json());

// Display main poster with hotspots
const canvas = document.getElementById('poster');
const ctx = canvas.getContext('2d');
const img = new Image();
img.src = offer.main_poster_url;
img.onload = () => {
  ctx.drawImage(img, 0, 0);
  
  // Draw hotspots as rectangles
  offer.hotspots.forEach(zone => {
    ctx.strokeStyle = 'rgba(255, 0, 0, 0.5)';
    ctx.lineWidth = 2;
    ctx.strokeRect(zone.x, zone.y, zone.width, zone.height);
  });
};

// Handle hotspot clicks
canvas.addEventListener('click', (e) => {
  const rect = canvas.getBoundingClientRect();
  const clickX = e.clientX - rect.left;
  const clickY = e.clientY - rect.top;
  
  // Find which hotspot was clicked
  const clicked = offer.hotspots.find(zone =>
    clickX >= zone.x && clickX < zone.x + zone.width &&
    clickY >= zone.y && clickY < zone.y + zone.height
  );
  
  if (clicked) {
    // Show item details modal
    showItemModal(clicked);
  }
});

// Show item details
function showItemModal(item) {
  console.log('Item:', item.item_name);
  console.log('Price:', item.item_price);
  console.log('Image:', item.item_image_url);
  console.log('Details:', item.item_description);
  // Display modal with above info
}
```

## Coordinates System
- Origin (0, 0) is at top-left of the poster image
- x increases to the right
- y increases downward
- Coordinates should match the poster image dimensions

## Notes
- Mobile app displays main poster with clickable zones
- Clicking a zone reveals detailed item information
- Each hotspot can have its own image, price, and description
- Offer can still have secondary images in the `images` array
