# AgriSmart AI — Advanced AI-Powered Smart Agriculture Platform

AgriSmart AI is a full-stack precision agriculture and agronomy intelligence SaaS platform built with **React + Vite + Tailwind CSS**, **Django + Django REST Framework + JWT**, **PostgreSQL** (with SQLite local fallback), **Scikit-learn**, **PyTorch + OpenCV**, and **LangChain + ChromaDB**.

---

## Key Features & Modules

1. **Authentication & RBAC (`apps.accounts`)**
   - Farmer registration, JWT login/logout with refresh token rotation & blacklisting, profile management, password updates, and `farmer` / `admin` role guards.
2. **Farmer Dashboard & Farm/Crop/Soil CRUD (`apps.farms`, `apps.crops`, `apps.soil`, `apps.analytics`)**
   - Interactive Recharts analytics for monthly revenue vs. expenses, crop growth stages, NPK comparisons, soil health scoring (0–100), live weather, and recent farming activities.
3. **AI Crop & Fertilizer Advisory (`apps.recommendations`, `ai_services/crop_recommendation/`)**
   - Trained Scikit-learn `RandomForestClassifier` on `datasets/crop_recommendation_dataset.csv` (22 crops, 2,200 rows) predicting top crops with confidence scores, agronomic reasoning, soil suitability, and further analysis tips.
   - Soil-test fertilizer guidance grounded in ICAR/FAO ranges that explicitly requests missing NPK/pH values and avoids fabricated chemical dosages.
4. **AI Plant Disease Detection (`apps.disease_detection`, `ai_services/disease_detection/`)**
   - Validated leaf image upload, OpenCV HSV chlorosis/necrosis analysis, and PyTorch MobileNetV2 classification pipeline (`train.py` included for PlantVillage-format datasets).
   - **Transparency:** When no trained `.pth` weights file is loaded, the API and UI explicitly mark predictions as **Demo / Untrained** and never claim a verified diagnosis.
5. **AI Farming Assistant & RAG Knowledge Base (`apps.ai_assistant`, `apps.knowledge_base`, `ai_services/llm/`, `ai_services/rag/`)**
   - Bilingual (**English & Telugu**) LangChain assistant using backend `.env` LLM API keys (OpenAI, Google Gemini, Groq, or OpenAI-compatible endpoints) with persistent chat history and automatic farm/crop/soil context injection.
   - Upload agricultural `.pdf`, `.txt`, `.md` files -> `pypdf` extraction -> `RecursiveCharacterTextSplitter` -> ChromaDB persistent vector embeddings -> semantic search + cited RAG answers.
6. **Live Weather (`apps.weather`)**
   - Live Open-Meteo API integration (temperature, humidity, rainfall, wind speed, 7-day forecast) with source attribution and timestamp; optional OpenWeatherMap support.
7. **Smart Irrigation & IoT (`apps.irrigation`)**
   - ESP32/Arduino-compatible node registry, simulated telemetry generator, HTTP ingest endpoint, MQTT architecture (`documentation/IOT_MQTT_ARCHITECTURE.md`), and strict explicit user-authorization safety interlock before pump activation.
8. **Market Prices (`apps.market_prices`) & Financial Ledger (`apps.finance`)**
   - Optional live `data.gov.in` Agmarknet integration + clearly labelled historical reference dataset (`datasets/sample_market_prices.csv`).
   - Full expense/income ledger with monthly profit/loss analytics.
9. **Admin Console (`apps.analytics`, `apps.accounts`)**
   - User management, farm/crop oversight, AI module usage charts, and disease detection monitoring.

---

## Project Structure

```text
AgriSmart-AI/
├── frontend/                  # React + Vite + Tailwind CSS + Recharts + Axios
├── backend/
│   ├── config/                # Django settings, JWT, CORS, drf-spectacular Swagger
│   ├── apps/                  # 13 modular Django apps
│   ├── manage.py
│   └── requirements.txt
├── ai_services/
│   ├── crop_recommendation/   # Scikit-learn training & inference
│   ├── disease_detection/     # OpenCV preprocessing & PyTorch MobileNetV2
│   ├── rag/                   # LangChain + ChromaDB vector pipeline
│   └── llm/                   # Bilingual LLM orchestration (OpenAI/Gemini/Groq)
├── knowledge_base/            # Built-in ICAR & IPM agronomic guides
├── datasets/                  # Labelled crop & market price datasets
├── documentation/             # API & IoT/MQTT architecture docs
├── .env.example
└── README.md
```

---

## Windows PowerShell Installation & Execution

### 1. Environment Configuration
```powershell
Copy-Item .env.example .env
```
Edit `.env` to configure:
- **Database:** Leave `DB_ENGINE=sqlite` for instant local development, or set `DB_ENGINE=postgresql` with your PostgreSQL credentials.
- **AI Assistant:** Use a supported cloud provider and its API key, or run Ollama locally without a cloud key (instructions below). Keep keys only in `.env` (or `backend/.env`), never in frontend code or chat, and restart Django after changing the file.
- **Optional:** `DATA_GOV_API_KEY` for live Agmarknet mandi prices; `OPENWEATHER_API_KEY` if switching weather from Open-Meteo.

The Live Weather page fetches current conditions and a seven-day forecast from Open-Meteo without an API key. If OpenWeatherMap is selected for current conditions, Open-Meteo still supplies the seven-day forecast.

### 2. Backend Setup (PowerShell)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install torch torchvision --extra-index-url https://download.pytorch.org/whl/cpu

cd ..
# Train & evaluate the Scikit-learn crop recommendation model
.\backend\.venv\Scripts\python.exe ai_services\crop_recommendation\train.py

# Run database migrations & seed demo data
cd backend
.\.venv\Scripts\python.exe manage.py makemigrations
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo_data

# Start Django API server
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8005
```
Backend runs at `http://127.0.0.1:8005` (Swagger Docs at `http://127.0.0.1:8005/api/docs/`).

### 3. Frontend Setup (New PowerShell Terminal)
```powershell
cd frontend
npm install
npm run dev
```
Frontend runs at `http://localhost:5173`.

### 4. Seeded Demo Accounts (Local Testing)
- **Farmer Account:** `farmer_ravi` / `Farmer@1234`
- **Admin Account:** `admin_agri` / `Admin@1234`

### Local AI Assistant with Ollama (No Cloud API Key)
Install Ollama for Windows, then in PowerShell download a small local model:
```powershell
ollama pull qwen2.5:1.5b
ollama pull moondream
```
Set these values in the project `.env` (or `backend/.env`), replacing the cloud provider settings:
```dotenv
LLM_PROVIDER=openai_compatible
LLM_MODEL=qwen2.5:1.5b
LLM_BASE_URL=http://127.0.0.1:11434/v1
VISION_MODEL=moondream:latest
```
Restart Django and open **AI Farming Assistant**. Keep the Ollama service running while using chat. The photo scan can use the local Moondream vision model; images are not sent to an external provider. Its output is advisory screening, not a confirmed plant-disease diagnosis.

---

## Training the Plant Disease Model (Optional)
The PlantVillage images are licensed CC-BY-SA-3.0. The preparation command downloads its published train/test splits (about 2 GB) and exports them to the directory expected by the trainer. The full dataset has 54,306 images; training on CPU can take a long time. Field images may differ from the dataset's controlled backgrounds, so outputs remain screening aids and not lab-confirmed diagnoses.
```powershell
.\backend\.venv\Scripts\python.exe ai_services\disease_detection\prepare_dataset.py
.\backend\.venv\Scripts\python.exe ai_services\disease_detection\train.py --data-dir ai_services\disease_detection\data\plantvillage --epochs 3 --batch-size 16
```
For a faster CPU-only initial model, train a balanced subset at the shared 160-by-160 input size while keeping the MobileNetV2 feature extractor fixed:
```powershell
.\backend\.venv\Scripts\python.exe ai_services\disease_detection\train.py --data-dir ai_services\disease_detection\data\plantvillage --epochs 3 --batch-size 64 --max-train-per-class 60 --max-val-per-class 20 --freeze-backbone --min-validation-accuracy 0.80
```
The trainer promotes weights only if validation reaches the configured minimum (80% by default). This score is for PlantVillage's held-out split only; it does not establish accuracy on field photos.
The trainer saves local weights and class names under `ai_services/disease_detection/weights/`; these generated files are excluded from Git. Cite Mohanty, Hughes, and Salathé (2016) and preserve the dataset license if redistributing the dataset or derived materials.

## Testing Instructions
Run the Django automated test suite:
```powershell
cd backend
.\.venv\Scripts\python.exe manage.py test
```
Run frontend production build verification:
```powershell
cd frontend
npm run build
```

## Free Test Deployment (Vercel + Render)
The frontend is deployed on Vercel. The Django API can be created from the root `render.yaml` Blueprint by connecting this GitHub repository in the Render dashboard and applying the Blueprint. It provisions a free Render web service and PostgreSQL database for testing.

Render's free web service can sleep when idle, and its free PostgreSQL database expires after 30 days. Do not use this configuration for production or important data.

After the Render service is live:
1. The Vercel rewrite in `frontend/vercel.json` sends `/api/*` requests to `https://agrismart-api.onrender.com/api/*`, matching the service name in `render.yaml`. If Render assigns a different public hostname, update the rewrite destination to that service's `.onrender.com` URL.
2. Deploy the Render Blueprint and wait for `https://agrismart-api.onrender.com/api/health/` to return a JSON status response. The Vercel frontend uses this API rewrite by default, so it does not need `VITE_API_BASE_URL` set.
3. Register a farmer account on the deployed frontend. Do not use the local seeded demo passwords on a public deployment.

## Production Deployment Notes
1. Set `DJANGO_DEBUG=False`, a strong `DJANGO_SECRET_KEY`, and `DB_ENGINE=postgresql`.
2. Set `DATABASE_URL` to a persistent PostgreSQL database URL. `DJANGO_ALLOWED_HOSTS` should contain the API host; `RENDER_EXTERNAL_HOSTNAME` is also allowed automatically on Render. Set `CORS_ALLOWED_ORIGINS` to the deployed frontend origin.
3. Build the frontend (`npm run build`) and serve `frontend/dist/` via Nginx/Vercel/CDN, setting `VITE_API_BASE_URL` to the API's HTTPS `/api` URL.
4. Run `python manage.py collectstatic` before starting the production WSGI/ASGI server.
