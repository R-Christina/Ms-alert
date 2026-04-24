import json
import asyncio
from aiokafka import AIOKafkaConsumer

from alert.config import settings
from alert.domains.alert import Alert
from alert.domains.ws_manager import manager
from alert.repositories.alert_repository import alert_repository


async def consume_alerts() -> None:
    """
    Boucle principale : consomme les alertes depuis Kafka,
    les stocke en MongoDB et les diffuse via WebSocket.
    """
    consumer = AIOKafkaConsumer(
        settings.kafka_topic,
        bootstrap_servers=settings.kafka_bootstrap_servers,
        group_id=settings.kafka_group_id,
        value_deserializer=lambda raw: json.loads(raw.decode("utf-8")),
        auto_offset_reset="earliest",
    )

    while True:
        try:
            await consumer.start()
            print(f"[Kafka] Connecté — topic: {settings.kafka_topic}")
            break
        except Exception as e:
            print(f"[Kafka] Connexion échouée ({e}), retry dans 5s…")
            await asyncio.sleep(5)

    try:
        async for msg in consumer:
            raw: dict = msg.value
            print(f"\n[Kafka] ← Message reçu:")
            for k, v in raw.items():
                print(f"         {k}: {v}")

            try:
                alert = Alert(**raw)
            except Exception as e:
                print(f"[Kafka] ✗ Message invalide ignoré: {e}")
                continue

            await alert_repository.save(alert)
            print(f"[Mongo] ✓ Sauvegardé  — event_id={alert.event_id}  zone={alert.zone_id}  severite={alert.severite}")

            await manager.broadcast(alert.to_mongo())
            print(f"[WS]    ✓ Diffusé     — {len(manager._connections)} client(s) connecté(s)")

    finally:
        await consumer.stop()