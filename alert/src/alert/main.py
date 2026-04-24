import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from alert.controllers.alert_controller import router
from alert.domains.kafka_consumer import consume_alerts


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(consume_alerts())
    yield
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass


app = FastAPI(
    title="ms-alerte — urbanHub",
    description=(
        "Consomme les alertes depuis Kafka, les stocke en MongoDB "
        "et les diffuse en temps réel via WebSocket.\n\n"
        "**WebSocket** : `ws://localhost:8005/alerts/ws`"
    ),
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(router)


@app.get("/health", tags=["Santé"])
async def health():
    return {"status": "ok", "service": "ms-alerte"}