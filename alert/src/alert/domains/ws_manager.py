import json
from fastapi import WebSocket


class ConnectionManager:
    """Gère les connexions WebSocket actives (dashboard clients)."""

    def __init__(self) -> None:
        self._connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections.append(websocket)
        print(f"[WS] Client connecté. Total: {len(self._connections)}")

    def disconnect(self, websocket: WebSocket) -> None:
        self._connections.remove(websocket)
        print(f"[WS] Client déconnecté. Total: {len(self._connections)}")

    async def broadcast(self, data: dict) -> None:
        """Envoie une alerte à tous les clients connectés."""
        message = json.dumps(data, default=str)
        for ws in list(self._connections):
            try:
                await ws.send_text(message)
            except Exception:
                self.disconnect(ws)


# Instance partagée
manager = ConnectionManager()