# EchoAd Real-Time Prediction Engine

This repository contains the complete end-to-end implementation for the EchoAd Assessment. It consists of an ML training pipeline, a FastAPI realtime backend, a dummy producer simulating traffic, and a React + Vite dashboard.

## Folder Structure
```
echoad-assessment/
├── backend/
│   ├── models/                  # ctr_pipeline.pkl (generated)
│   ├── train_model.py           # trains & saves pipeline
│   ├── main.py                  # FastAPI app + queue + WS
│   ├── producer.py              # live ad request generator
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   └── Dashboard.tsx    # main live table + WS logic
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── index.html
│   ├── tailwind.config.js
│   ├── vite.config.ts
│   └── package.json
└── ad_logs.csv                  # Dataset for ML
```

## How to Run

Follow these steps exactly to run the full pipeline locally:

### 1. Train the Model
1. Open a terminal in the `backend/` directory.
2. Ensure you have the `ad_logs.csv` in the root `echoad-assessment/` folder.
3. Install dependencies: `pip install -r requirements.txt`
4. Run: `python train_model.py`
   - You should see output confirming `models/ctr_pipeline.pkl` was saved successfully.

### 2. Start the Backend API
1. Still inside `backend/`, start FastAPI with Uvicorn:
   ```bash
   uvicorn main:app --reload
   ```
2. The server will launch on `http://localhost:8000` and the WebSocket endpoint will be ready.

### 3. Run the Ad Request Producer
1. Open a **new terminal** in the `backend/` directory.
2. Run the generator script:
   ```bash
   python producer.py
   ```
3. It will simulate and push new requests to the FastAPI queue every 2 seconds.

### 4. Start the Frontend Dashboard
1. Open a **new terminal** in the `frontend/` directory.
2. Install NodeJS requirements:
   ```bash
   npm install
   ```
3. Boot the dev server:
   ```bash
   npm run dev
   ```
4. Click the URL (e.g. `http://localhost:5173`) to view your professional EchoAd Dashboard updating live via WebSockets.
