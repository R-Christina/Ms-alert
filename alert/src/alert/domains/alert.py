from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class AlertType(str, Enum):
    congestion_detectee = "congestion_detectee"
    anomalie_trafic = "anomalie_trafic"
    fluide_anormal = "fluide_anormal"
    capteur_probleme = "capteur_probleme"


class Severite(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class Alert(BaseModel):
    """Modèle d'alerte reçu depuis Kafka."""

    event_id: str
    zone_id: str
    date_heure: datetime
    type: AlertType
    severite: Severite
    description: str
    received_at: datetime = Field(default_factory=datetime.utcnow)

    def to_mongo(self) -> dict:
        data = self.model_dump()
        data["date_heure"] = self.date_heure.isoformat()
        data["received_at"] = self.received_at.isoformat()
        return data