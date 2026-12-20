# AgriSmart AI — REST API Documentation

Interactive Swagger/OpenAPI documentation is served live by the Django backend at:
- **Swagger UI:** `http://127.0.0.1:8005/api/docs/`
- **OpenAPI Schema JSON:** `http://127.0.0.1:8005/api/schema/`

All protected endpoints require header:
`Authorization: Bearer <access_token>`

## 1. Authentication & Accounts (`/api/auth/`)
| Method | Endpoint | Description | Auth |
| --- | --- | --- | --- |
| POST | `/api/auth/register/` | Register farmer account, returns JWT tokens | Public |
| POST | `/api/auth/login/` | Authenticate & receive JWT access/refresh tokens | Public |
| POST | `/api/auth/logout/` | Blacklist refresh token | Authenticated |
| POST | `/api/auth/token/refresh/` | Rotate access token | Public (refresh token) |
| GET / PATCH | `/api/auth/profile/` | Retrieve or update user profile | Authenticated |
| POST | `/api/auth/change-password/` | Update account password | Authenticated |
| GET | `/api/auth/admin/users/` | List/search registered users | Admin role |
| GET / PATCH / DELETE | `/api/auth/admin/users/<id>/` | Manage user role & active status | Admin role |

## 2. Farms, Crops & Soil (`/api/farms/`, `/api/crops/`, `/api/soil/`)
- `GET / POST /api/farms/`, `GET / PATCH / DELETE /api/farms/<id>/` (filters: `search`, `soil_type`)
- `GET / POST /api/crops/`, `GET / PATCH / DELETE /api/crops/<id>/` (filters: `search`, `growth_stage`, `farm`, `season`)
- `GET / POST /api/crops/<id>/activities/` — View or append crop history operations
- `GET / POST /api/soil/`, `GET / DELETE /api/soil/<id>/`, `GET /api/soil/summary/`

## 3. AI & ML Endpoints
- `GET / POST /api/recommendations/crop/` — Scikit-learn RandomForest crop recommendation (N, P, K, temp, humidity, pH, rainfall, location, season)
- `GET / POST /api/recommendations/fertilizer/` — ICAR/FAO nutrient & pH guidance (explicitly requests missing fields)
- `POST /api/disease-detection/predict/` — Multipart image upload (`image`, `crop_label`, `notes`) processed via OpenCV + PyTorch (returns explicit `model_status: "demo_untrained"` when `.pth` weights are absent)
- `GET /api/disease-detection/history/`, `DELETE /api/disease-detection/history/<id>/`
- `GET /api/assistant/status/`, `GET / POST /api/assistant/sessions/`, `POST /api/assistant/chat/` — LangChain LLM assistant (English `en` & Telugu `te`, farm context, history, optional RAG)
- `GET / POST /api/knowledge-base/documents/`, `DELETE /api/knowledge-base/documents/<id>/`
- `POST /api/knowledge-base/seed-defaults/`, `POST /api/knowledge-base/search/`, `POST /api/knowledge-base/ask/` — ChromaDB RAG pipeline

## 4. Weather, IoT Irrigation, Market Prices, Finance & Analytics
- `GET /api/weather/current/?location=Guntur`, `GET /api/weather/history/` — Open-Meteo live weather & 7-day forecast
- `GET / POST /api/irrigation/`, `POST /api/irrigation/<id>/simulate-reading/`, `POST /api/irrigation/<id>/ingest/`, `POST /api/irrigation/<id>/control/`
- `GET /api/market-prices/`, `GET /api/market-prices/history/`, `POST /api/market-prices/sync-live/`
- `GET / POST /api/finance/`, `GET /api/finance/summary/`
- `GET /api/analytics/farmer-dashboard/`, `GET /api/analytics/admin-dashboard/` (Admin role)
