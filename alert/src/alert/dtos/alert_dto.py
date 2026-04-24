from pydantic import BaseModel
from alert.domains.alert import AlertType, Severite


class AlertResponse(BaseModel):
    """DTO renvoyé par l'API REST."""

    event_id: str
    zone_id: str
    date_heure: str
    type: AlertType
    severite: Severite
    description: str
    received_at: str

    model_config = {"from_attributes": True}