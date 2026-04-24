from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query

from alert.domains.alert import AlertType, Severite
from alert.domains.ws_manager import manager
from alert.repositories.alert_repository import alert_repository

router = APIRouter(prefix="/alerts", tags=["Alertes"])


# ── WebSocket ─────────────────────────────────────────────────────────────────

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    Connexion WebSocket temps réel.
    Chaque alerte reçue depuis Kafka est immédiatement poussée ici.
    """
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)


# ── REST ──────────────────────────────────────────────────────────────────────

@router.get(
    "/recent",
    summary="Dernières alertes",
    description="Retourne les N dernières alertes stockées en MongoDB.",
)
async def get_recent_alerts(
    limit: int = Query(default=20, ge=1, le=200, description="Nombre d'alertes à retourner"),
):
    alerts = await alert_repository.find_recent(limit=limit)
    return {"count": len(alerts), "alerts": alerts}


@router.get(
    "/zone/{zone_id}",
    summary="Alertes par zone",
    description="Filtre les alertes pour une zone géographique donnée.",
)
async def get_alerts_by_zone(
    zone_id: str,
    limit: int = Query(default=20, ge=1, le=200),
):
    alerts = await alert_repository.find_by_zone(zone_id=zone_id, limit=limit)
    return {"zone_id": zone_id, "count": len(alerts), "alerts": alerts}


@router.get(
    "/severite/{severite}",
    summary="Alertes par sévérité",
    description="Filtre les alertes par niveau de sévérité : low | medium | high | critical.",
)
async def get_alerts_by_severite(
    severite: Severite,
    limit: int = Query(default=20, ge=1, le=200),
):
    alerts = await alert_repository.find_by_severite(severite=severite.value, limit=limit)
    return {"severite": severite, "count": len(alerts), "alerts": alerts}