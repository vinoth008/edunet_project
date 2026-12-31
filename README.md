# Integrated AI-Based EV Intelligence System (VoltAI)

An industry-grade, full-stack prototype EV intelligence platform featuring:
- **Backend**: Django 5 + Django REST Framework + JWT (`simplejwt`) + OpenAPI/Swagger (`drf-spectacular`)
- **AI / ML Engine**: Scikit-learn (`RandomForestRegressor`, `GradientBoostingRegressor`, `RandomForestClassifier`, `IsolationForest`, `DecisionTreeClassifier`, `KMeans`) + Physics-informed **Battery Digital Twin** + Smart Charging Optimizer + Dijkstra/Emergency Energy Rescue + Grounded AI EV Assistant
- **Web Dashboard**: React + Vite + Tailwind CSS + Recharts (dark futuristic UI)
- **Mobile App**: React Native + Expo Router (`SecureStore` JWT auth)
- **CI / CD**: GitHub Actions (`ci.yml` + `deploy-pages.yml` targeting `https://vinoth008.github.io/edunet_project/`)

> **Prototype Disclaimer**: ML models are trained on deterministic seeded synthetic EV datasets. Predictions and fault classifications are prototype estimates and do not certify real-world vehicle safety or diagnostics.

## Quick Start

### 1. Backend (Django + ML Engine)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m ai_engine.train_all
.\.venv\Scripts\python.exe manage.py makemigrations
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo_data
.\.venv\Scripts\python.exe manage.py runserver
```
Open API docs at `http://localhost:8000/api/v1/docs/`.

Demo logins:
- **Owner**: `owner@evintel.dev` / `DemoPass123!`
- **Admin**: `admin@evintel.dev` / `AdminPass123!`

### 2. Web Dashboard (React + Vite)
```powershell
cd web
npm.cmd install
npm.cmd run dev
```

### 3. Mobile App (React Native + Expo)
```powershell
cd mobile
npm.cmd install
npx expo start
```

### 4. Run Tests
```powershell
cd backend
.\.venv\Scripts\pytest.exe
```

## Live Web Deployment (GitHub Pages)
Push this repository to `https://github.com/vinoth008/edunet_project` (`main` branch).
The included `.github/workflows/deploy-pages.yml` automatically builds `web/` with `VITE_BASE_PATH=/edunet_project/` and deploys to `https://vinoth008.github.io/edunet_project/`.
