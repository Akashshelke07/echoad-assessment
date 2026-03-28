# EchoAd Backend Services

## Setup

1. (Optional) Create a virtual environment: `python -m venv venv` and activate it (e.g. `venv\Scripts\activate` on Windows)
2. Install requirements:
   ```bash
   pip install -r requirements.txt
   ```
3. Run Model Training (requires `ad_logs.csv` located in the root `echoad-assessment` folder):
   ```bash
   python train_model.py
   ```
4. Start the FastAPI server (Queue & WebSockets):
   ```bash
   uvicorn main:app --reload
   ```
5. In a separate terminal, run the Ad Request Producer to simulate real-time traffic:
   ```bash
   python producer.py
   ```
