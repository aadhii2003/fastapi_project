from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from .database import engine, Base
from .routers import auth, admin, company, user
from .routers import offers
# Import the auth logic file (aliased to avoid conflict with the auth router)
from . import auth as authentication_logic 

# Create Tables (For dev only - use Alembic for production migrations)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="D4D Clone Backend")

# Include Routers
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(company.router)
app.include_router(user.router)
app.include_router(offers.router)

# Serve the admin frontend as static files at /admin-frontend
project_root = Path(__file__).resolve().parent.parent
frontend_dir = project_root / 'frontend' / 'admin'
app.mount("/admin-frontend", StaticFiles(directory=str(frontend_dir), html=True), name="admin_frontend")

@app.get("/")
def root():
    return {"message": "Welcome to D4D Backend API"}

# --- TEMPORARY TOOL FOR PASSWORD HASHING ---
# Use this in your browser to get the correct hash for your database
@app.get("/generate-hash")
def generate_hash_tool(password: str):
    # This uses the exact same hashing logic as your login system
    hashed_value = authentication_logic.get_password_hash(password)
    return {
        "input_password": password,
        "hash_to_copy_to_db": hashed_value,
        "instruction": "Copy the 'hash_to_copy_to_db' string and paste it into your MySQL 'hashed_password' column."
    }