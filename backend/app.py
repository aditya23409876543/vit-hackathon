from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import asyncio, time
from transformers import pipeline
from collections import deque

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

sentiment_pipe = pipeline("sentiment-analysis")
recent_posts = deque(maxlen=1000)
clients = set()
posts_timestamps = deque()
WINDOW_SECONDS = 60 * 5

class IngestItem(BaseModel):
    platform: str
    author: str | None = None
    text: str
    timestamp: float | None = None

async def broadcast(message: dict):
    for ws in list(clients):
        try:
            await ws.send_json(message)
        except:
            clients.discard(ws)

@app.websocket('/ws')
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    clients.add(ws)
    try:
        while True:
            await asyncio.sleep(10)
    except WebSocketDisconnect:
        clients.discard(ws)

@app.post('/ingest')
async def ingest(item: IngestItem):
    now = item.timestamp or time.time()
    result = sentiment_pipe(item.text)[0]
    post = {
        'platform': item.platform,
        'author': item.author,
        'text': item.text,
        'timestamp': now,
        'sentiment': result['label'],
        'score': result['score'],
    }
    recent_posts.append(post)
    posts_timestamps.append(now)
    cutoff = now - WINDOW_SECONDS
    while posts_timestamps and posts_timestamps[0] < cutoff:
        posts_timestamps.popleft()
    rate_per_min = (len(posts_timestamps) / (WINDOW_SECONDS / 60)) if posts_timestamps else 0
    anomaly = rate_per_min > 10
    await broadcast({'type': 'new_post', 'post': post, 'rate_per_min': rate_per_min, 'anomaly': anomaly})
    return {'status': 'ok', 'anomaly': anomaly}

@app.get('/recent')
async def get_recent():
    return list(recent_posts)
