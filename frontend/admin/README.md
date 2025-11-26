# Admin Frontend

This folder contains a minimal standalone admin frontend for the D4D backend.

How to run

- Start the backend (from project root):

```powershell
cd c:\Users\Adith\OneDrive\Desktop\d4d_backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

- Open the admin frontend in your browser:

http://localhost:8000/admin-frontend/

Notes
- The frontend is mounted by the backend at `/admin-frontend`, so it is served from the same origin (no CORS changes needed).
- The login form posts to `/auth/login`. On success the frontend stores the `access_token` in `localStorage` under `d4d_token` and redirects to the dashboard.
- The dashboard attempts to fetch `/admin/companies` with the `Bearer` token. Ensure the logged-in user has the `admin` role.
