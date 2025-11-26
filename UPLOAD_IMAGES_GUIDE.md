# How to Create Offers with Clickable Hotspots

## Overview

**For Company (Admin):**
- Create an offer with a **main poster image URL**
- Define **hotspots** (clickable zones) on the poster with coordinates (x, y, width, height)
- Each hotspot has: item name, price, image URL, and description

**For Users:**
- See the main poster image
- Click on a hotspot area → see that product's image + details
- Can click multiple hotspots to explore all items on the poster

---

## Step 1: Login (Get Company Token)

**Endpoint:** `POST /auth/login`

**Request:**
```json
{
  "email": "company@example.com",
  "password": "company123"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "role": "company"
}
```

**Copy the `access_token`** - you'll need it for creating offers.

---

## Step 2: Create an Offer with Hotspots

**Endpoint:** `POST /company/add-offer-with-hotspots`

**Headers:**
```
Content-Type: application/json
Authorization: Bearer {your_access_token}
```

**Request Body:**
```json
{
  "title": "Furniture Store - Spring Collection 2025",
  "description": "Check out our new spring furniture collection. Click on items in the poster to see details!",
  "price": "Starting from $199",
  "expiry_date": "2025-12-31T23:59:59",
  "category_id": 1,
  "subcategory_id": 1,
  "main_poster_url": "https://example.com/posters/furniture-spring-2025.jpg",
  "image_urls": [],
  "hotspots": [
    {
      "x": 50,
      "y": 100,
      "width": 200,
      "height": 250,
      "item_name": "Modern Sofa",
      "item_price": "$599.99",
      "item_image_url": "https://example.com/products/sofa-modern-1.jpg",
      "item_description": "Comfortable 3-seater sofa with leather finish. Available in black, gray, and brown. Free delivery included."
    },
    {
      "x": 300,
      "y": 120,
      "width": 180,
      "height": 220,
      "item_name": "Coffee Table",
      "item_price": "$199.99",
      "item_image_url": "https://example.com/products/table-coffee-wood.jpg",
      "item_description": "Elegant wooden coffee table with glass top. Dimensions: 100x50x45cm. Matches any decor style."
    },
    {
      "x": 550,
      "y": 150,
      "width": 200,
      "height": 200,
      "item_name": "Accent Chair",
      "item_price": "$299.99",
      "item_image_url": "https://example.com/products/chair-accent-modern.jpg",
      "item_description": "Contemporary accent chair with cushioned seating and metal legs. Perfect for living rooms or bedrooms."
    },
    {
      "x": 150,
      "y": 380,
      "width": 220,
      "height": 240,
      "item_name": "Dining Table",
      "item_price": "$799.99",
      "item_image_url": "https://example.com/products/table-dining-oak.jpg",
      "item_description": "Spacious 6-seater dining table made from premium oak wood. Can extend to seat 8 people. Solid construction."
    }
  ]
}
```

**Response:**
```json
{
  "msg": "Offer with hotspots created successfully",
  "offer_id": 42,
  "hotspots_count": 4
}
```

---

## Understanding Hotspot Coordinates

The main poster is your image. Each hotspot is a **clickable rectangle** on that image.

```
Main Poster Image (1200 x 800 pixels)
┌────────────────────────────────────┐
│                                    │
│    Hotspot 1 (Sofa)                │
│    x=50, y=100                     │
│    width=200, height=250           │
│    [█████████████████]             │
│                                    │
│    Hotspot 2 (Table)               │
│    x=300, y=120                    │
│    [████████]                      │
│                                    │
└────────────────────────────────────┘
```

**How to find coordinates:**
1. Open your main poster image in an image editor (Photoshop, GIMP, or online tool)
2. Use the "measure" or "select rectangle" tool
3. For each product on the poster:
   - Note the **top-left corner** position (x, y)
   - Note the **width and height** of the box around that product
4. Use these values in the hotspots array

---

## Example: Real-World Setup

**Scenario:** You have a furniture poster image with 4 products arranged on it:

```
Image URL: https://s3.example.com/offers/furniture-poster.jpg
Image Size: 1200 x 800 pixels

Layout:
- Top-left: Sofa (roughly pixels 50-250 horizontally, 100-350 vertically)
- Top-middle: Coffee Table (roughly pixels 300-480 horizontally, 120-320 vertically)
- Top-right: Accent Chair (roughly pixels 550-750 horizontally, 150-350 vertically)
- Bottom-left: Dining Table (roughly pixels 150-370 horizontally, 380-620 vertically)
```

Create the offer with these hotspots:
```json
{
  "title": "Spring Furniture Sale",
  "main_poster_url": "https://s3.example.com/offers/furniture-poster.jpg",
  "hotspots": [
    {
      "x": 50, "y": 100, "width": 200, "height": 250,
      "item_name": "Modern Sofa",
      "item_price": "$599.99",
      "item_image_url": "https://s3.example.com/products/sofa.jpg",
      "item_description": "3-seater sofa..."
    },
    {
      "x": 300, "y": 120, "width": 180, "height": 200,
      "item_name": "Coffee Table",
      "item_price": "$199.99",
      "item_image_url": "https://s3.example.com/products/table.jpg",
      "item_description": "Wooden table..."
    },
    {
      "x": 550, "y": 150, "width": 200, "height": 200,
      "item_name": "Accent Chair",
      "item_price": "$299.99",
      "item_image_url": "https://s3.example.com/products/chair.jpg",
      "item_description": "Contemporary chair..."
    },
    {
      "x": 150, "y": 380, "width": 220, "height": 240,
      "item_name": "Dining Table",
      "item_price": "$799.99",
      "item_image_url": "https://s3.example.com/products/dining-table.jpg",
      "item_description": "6-seater table..."
    }
  ]
}
```

---

## What Happens on User Side (Mobile/Web App)

1. **User opens the offer** → sees the main poster image (1200 x 800 px)
2. **User clicks on a product area** (e.g., the sofa region) → hotspot is detected
3. **Modal/panel appears** showing:
   - Product image (item_image_url)
   - Product name (item_name)
   - Product price (item_price)
   - Product description (item_description)
4. **User can click other hotspots** → see different products
5. **User can close the modal** → click outside or close button

---

## API Endpoints for Users (Mobile App)

### Get List of All Offers
```
GET /offers/?company_id=1
```

### Get Offer Details with Hotspots
```
GET /offers/{offer_id}/details
```

**Response Example:**
```json
{
  "id": 42,
  "title": "Furniture Store - Spring Collection 2025",
  "description": "Check out our new spring furniture...",
  "price": "Starting from $199",
  "expiry_date": "2025-12-31T23:59:59",
  "main_poster_url": "https://example.com/posters/furniture-spring-2025.jpg",
  "company": {
    "id": 1,
    "name": "Furniture Store",
    "logo_url": "https://example.com/logo.jpg"
  },
  "hotspots": [
    {
      "id": 101,
      "x": 50,
      "y": 100,
      "width": 200,
      "height": 250,
      "item_name": "Modern Sofa",
      "item_price": "$599.99",
      "item_image_url": "https://example.com/products/sofa-modern-1.jpg",
      "item_description": "Comfortable 3-seater sofa..."
    },
    ...
  ],
  "images": []
}
```

---

## Testing in Postman

1. **Login** → get access_token
2. **POST to `/company/add-offer-with-hotspots`** with:
   - Headers: `Authorization: Bearer {access_token}`
   - Body: JSON with hotspots
3. **Check database** - offer and hotspots created ✅
4. **GET `/offers/{offer_id}/details`** → verify hotspots returned correctly
5. **Frontend renders** the poster with clickable hotspots

---

## Summary

- **Company side**: Create offer + define hotspot coordinates
- **User side**: Click hotspots → see product details
- **No file uploads needed**: Just use image URLs (HTTP/HTTPS)
- **Hotspots are rectangles** with coordinates you measure from your poster image
- **Each hotspot** stores one product's info (name, price, image, description)
