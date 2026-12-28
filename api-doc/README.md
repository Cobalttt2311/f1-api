# 📘 Formula 1 Analytics API — OpenCollection & Postman Docs (`api-doc`)

This directory contains the **OpenCollection (Bruno)** API documentation for both **`/api/v1`** and **`/api/v2`** of `f1-api`.

---

## 🌐 Live Demo (Production)

Test the deployed endpoints directly without running anything locally:

- **Swagger UI (Interactive Demo):** [https://f1-api-neon.vercel.app/docs](https://f1-api-neon.vercel.app/docs)
- **ReDoc Documentation:** [https://f1-api-neon.vercel.app/redoc](https://f1-api-neon.vercel.app/redoc)
- **Live Web App:** [https://f1-view-nine.vercel.app/dashboard](https://f1-view-nine.vercel.app/dashboard)
- **Production Base URLs:**
  - **API v2:** `https://f1-api-neon.vercel.app/api/v2`
  - **API v1:** `https://f1-api-neon.vercel.app/api/v1`

---

## 💻 Localhost Setup & Tutorial

To test against your local FastAPI server:

1. Start `f1-api` locally from the repository root:
   ```powershell
   cd f1-api
   .\venv\Scripts\Activate.ps1
   uvicorn main:app --reload --port 8000
   ```
2. Local endpoints will be available at:
   - **Swagger UI:** `http://127.0.0.1:8000/docs`
   - **API v2 Base URL:** `http://127.0.0.1:8000/api/v2`
   - **API v1 Base URL:** `http://127.0.0.1:8000/api/v1`

---

## 📂 Using OpenCollection (Bruno) or Postman

### Option 1: Bruno (OpenCollection)
1. Open **Bruno** and click **Open Collection**.
2. Select the folder: `f1-api/api-doc/Formula 1 Analytics API/`.
3. Select the `Formula 1` environment (configured in `environments/Formula 1.yml`):
   - `prodUrl`: `https://f1-api-neon.vercel.app/api` *(production demo)*
   - `devUrl`: `http://127.0.0.1:8000/api/v1` *(localhost)*

### Option 2: Postman
Import [`../Formula_1_API.postman_collection.json`](../Formula_1_API.postman_collection.json) directly into Postman. Collection variables include:
- `baseUrl`: `http://127.0.0.1:8000/api/v1`
- `baseUrlV2`: `http://127.0.0.1:8000/api/v2`

*(To test against production in Postman, update the collection variables to `https://f1-api-neon.vercel.app/api/v1` and `https://f1-api-neon.vercel.app/api/v2`.)*

---

## 🗂️ Collection Structure

```text
api-doc/Formula 1 Analytics API/
├── 1. Seasons & Participation/            # API v1
├── 2. Circuits/                           # API v1
├── 3. Drivers/                            # API v1
├── 4. Constructors/                       # API v1
├── 5. Races & Race Weekend/               # API v1
├── 5. Telemetry (FastF1)/                 # API v1
├── 6. Standings/                          # API v1
├── 7. Performance & Strategy Analytics/   # API v1
├── 8. API v2/                             # API v2 (40 component-scoped & server-computed endpoints)
├── System/                                # Health check
└── environments/Formula 1.yml             # Production & localhost environment variables
```
