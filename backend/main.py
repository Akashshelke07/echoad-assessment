import asyncio
import json
import logging
from typing import List, Dict, Any
from contextlib import asynccontextmanager
import pandas as pd
import joblib
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_PATH = "models/ctr_pipeline.pkl"
ad_queue: asyncio.Queue = asyncio.Queue()


class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: Dict[str, Any]):
        msg_str = json.dumps(message)
        dead_connections = []
        for connection in self.active_connections:
            try:
                await connection.send_text(msg_str)
            except Exception:
                dead_connections.append(connection)
        for dead in dead_connections:
            self.disconnect(dead)


manager = ConnectionManager()


async def process_ad_queue():
    logger.info("Starting background ML prediction consumer...")
    while True:
        try:
            req_data = await ad_queue.get()

            if model_pipeline is None:
                prediction_prob = 0.0
            else:
                features = pd.DataFrame([{
                    "site_category": req_data["site_category"],
                    "device_type":   req_data["device_type"],
                    "user_region":   req_data["user_region"],
                    "user_age":      req_data["user_age"],
                    "bid_price":     req_data["bid_price"],
                    "ad_position":   req_data["ad_position"],
                }])
                probs = model_pipeline.predict_proba(features)
                prediction_prob = float(probs[0][1])

            result = {**req_data, "predicted_ctr": prediction_prob}
            await manager.broadcast(result)
            ad_queue.task_done()

        except Exception as e:
            logger.error(f"Error processing ad from queue: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    asyncio.create_task(process_ad_queue())
    yield


app = FastAPI(title="EchoAd Prediction Engine", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

try:
    model_pipeline = joblib.load(MODEL_PATH)
    logger.info("Successfully loaded CTR ML pipeline.")
except Exception as e:
    logger.error(f"Failed to load ML model: {e}")
    model_pipeline = None


class AdRequest(BaseModel):
    ad_id: str
    timestamp: str
    site_category: str
    device_type: str
    user_region: str
    user_age: int
    bid_price: float
    ad_position: str


@app.post("/ad-request")
async def receive_ad_request(request: AdRequest):
    await ad_queue.put(request.model_dump())
    return {"status": "enqueued", "ad_id": request.ad_id}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)