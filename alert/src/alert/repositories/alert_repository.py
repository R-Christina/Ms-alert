from motor.motor_asyncio import AsyncIOMotorClient

from alert.config import settings
from alert.domains.alert import Alert


class AlertRepository:
    """Gère la persistance des alertes en MongoDB."""

    def __init__(self) -> None:
        self._client = AsyncIOMotorClient(settings.mongo_uri)
        self._collection = self._client[settings.mongo_db]["alertes"]

    async def save(self, alert: Alert) -> None:
        await self._collection.insert_one(alert.to_mongo())

    async def find_recent(self, limit: int = 50) -> list[dict]:
        cursor = (
            self._collection.find({}, {"_id": 0})
            .sort("received_at", -1)
            .limit(limit)
        )
        return await cursor.to_list(length=limit)

    async def find_by_zone(self, zone_id: str, limit: int = 50) -> list[dict]:
        cursor = (
            self._collection.find({"zone_id": zone_id}, {"_id": 0})
            .sort("received_at", -1)
            .limit(limit)
        )
        return await cursor.to_list(length=limit)

    async def find_by_severite(self, severite: str, limit: int = 50) -> list[dict]:
        cursor = (
            self._collection.find({"severite": severite}, {"_id": 0})
            .sort("received_at", -1)
            .limit(limit)
        )
        return await cursor.to_list(length=limit)

    def close(self) -> None:
        self._client.close()


alert_repository = AlertRepository()