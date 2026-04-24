"""
Simulateur d'alertes Kafka — urbanHub ms-alerte
================================================
Lance ce script depuis ta machine (PAS dans Docker) :

    pip install kafka-python
    python alert/tests/simulate_kafka_producer.py

Options :
    --once      Envoie une seule alerte et quitte
    --interval  Secondes entre chaque alerte (défaut: 3)

Exemples :
    python alert/tests/simulate_kafka_producer.py
    python alert/tests/simulate_kafka_producer.py --once
    python alert/tests/simulate_kafka_producer.py --interval 1
"""

import argparse
import json
import random
import time
import uuid
from datetime import datetime, timezone

from kafka import KafkaProducer

KAFKA_BOOTSTRAP = "localhost:9093"
TOPIC = "urbanhub.alertes"

TYPES = [
    "congestion_detectee",
    "anomalie_trafic",
    "fluide_anormal",
    "capteur_probleme",
]

SEVERITES = ["low", "medium", "high", "critical"]

DESCRIPTIONS = {
    "congestion_detectee": "Embouteillage important détecté sur l'axe principal.",
    "anomalie_trafic":     "Comportement de trafic anormal — possible incident.",
    "fluide_anormal":      "Débit de fluide hors des seuils normaux.",
    "capteur_probleme":    "Le capteur ne répond plus ou envoie des valeurs incohérentes.",
}

ZONES = ["zone_nord_01", "zone_sud_03", "zone_centre_07", "zone_est_12"]


def make_alert() -> dict:
    alert_type = random.choice(TYPES)
    return {
        "event_id":    str(uuid.uuid4())[:10],
        "zone_id":     random.choice(ZONES),
        "date_heure":  datetime.now(timezone.utc).isoformat(),
        "type":        alert_type,
        "severite":    random.choice(SEVERITES),
        "description": DESCRIPTIONS[alert_type],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--once",     action="store_true", help="Envoie une seule alerte")
    parser.add_argument("--interval", type=float, default=3, help="Secondes entre alertes")
    args = parser.parse_args()

    producer = KafkaProducer(
        bootstrap_servers=KAFKA_BOOTSTRAP,
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),
    )
    print(f"[Producer] Connecté → {KAFKA_BOOTSTRAP}  |  topic: {TOPIC}\n")

    try:
        if args.once:
            alert = make_alert()
            producer.send(TOPIC, alert)
            producer.flush()
            print(f"[Producer] ✓ Alerte envoyée:\n{json.dumps(alert, indent=2)}")
        else:
            print(f"Envoi toutes les {args.interval}s — Ctrl+C pour arrêter\n")
            while True:
                alert = make_alert()
                producer.send(TOPIC, alert)
                producer.flush()
                print(f"[Producer] ✓ {alert['type']} | {alert['severite']} | zone={alert['zone_id']}")
                time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\n[Producer] Arrêté.")
    finally:
        producer.close()


if __name__ == "__main__":
    main()