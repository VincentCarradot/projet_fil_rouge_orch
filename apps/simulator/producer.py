#!/usr/bin/env python3
"""Simulateur d'ingestion MIMIC-IV vers Kafka."""

import json
import logging
import os
import sys
import time
import urllib.request
from typing import Dict, Optional

import click
import pandas as pd
from confluent_kafka import Producer
from confluent_kafka.avro import AvroProducer, loads


# Configuration globale du logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class MimicSimulator:
    """Simulateur de streaming MIMIC-IV vers Kafka."""

    def __init__(
        self,
        bootstrap_servers: str,
        schema_registry_url: str,
        topic: str,
        data_path: str,
    ):
        # Paramètres de connexion et de configuration
        self.bootstrap_servers = bootstrap_servers
        self.schema_registry_url = schema_registry_url
        self.topic = topic
        self.data_path = data_path

        # Attributs internes
        self.producer = None
        self.use_avro = False  # Indique si on utilise Avro ou JSON
        self.value_schema = None
        self.events_sent = 0
        self.errors = 0

        # Initialisation du producer Kafka
        self._init_producer()

    def _resolve_schema_path(self) -> str:
        """
        Résout dynamiquement le chemin du fichier vitals.avsc
        par rapport à l'emplacement du script.
        """
        here = os.path.dirname(os.path.abspath(__file__))
        return os.path.abspath(
            os.path.join(here, "..", "..", "schemas", "avro", "vitals.avsc")
        )

    def _init_producer(self) -> None:
        """
        Initialise le producer Kafka.
        - Si le Schema Registry est joignable → mode Avro
        - Sinon → fallback en JSON
        """
        common_conf = {
            "bootstrap.servers": self.bootstrap_servers,
            "client.id": "mimic-simulator",
            "acks": "all",  # Garantit l'accusé de réception complet
        }

        schema_path = self._resolve_schema_path()

        try:
            # Vérifie que le schéma Avro existe
            if not os.path.exists(schema_path):
                raise FileNotFoundError(f"Schema Avro introuvable: {schema_path}")

            # Charge le schéma Avro depuis le fichier
            with open(schema_path, "r", encoding="utf-8") as f:
                self.value_schema = loads(f.read())

            # Test de connectivité au Schema Registry
            if self._schema_registry_reachable(self.schema_registry_url):
                avro_conf = dict(common_conf)
                avro_conf["schema.registry.url"] = self.schema_registry_url

                # Initialisation en mode Avro
                self.producer = AvroProducer(avro_conf)
                self.use_avro = True
                logger.info("Producer initialise en mode Avro")
            else:
                # Si non joignable → fallback JSON
                logger.warning(
                    "Schema Registry non joignable (%s), demarrage en JSON.",
                    self.schema_registry_url,
                )
                self.producer = Producer(common_conf)
                self.use_avro = False

        except Exception as exc:
            # En cas d'erreur quelconque → fallback JSON
            logger.warning(
                "Mode Avro indisponible (%s). Bascule en mode JSON pour test local.",
                exc,
            )
            self.producer = Producer(common_conf)
            self.use_avro = False

    def _schema_registry_reachable(self, url: str) -> bool:
        """
        Vérifie si le Schema Registry est accessible
        en appelant l'endpoint /subjects.
        """
        try:
            req = urllib.request.Request(
                url=url.rstrip("/") + "/subjects", method="GET"
            )
            with urllib.request.urlopen(req, timeout=1.5):
                return True
        except Exception:
            return False

    def load_data(self) -> pd.DataFrame:
        """
        Charge et nettoie les données depuis chartevents.csv.
        Applique :
        - Vérification des colonnes
        - Filtrage des itemid pertinents
        - Suppression des valeurs nulles
        - Conversion des types
        - Tri chronologique
        """
        logger.info("Chargement des donnees depuis %s", self.data_path)
        df = pd.read_csv(self.data_path, low_memory=False)

        # Vérification des colonnes obligatoires
        required_cols = {"subject_id", "charttime", "itemid", "valuenum", "valueuom"}
        if not required_cols.issubset(df.columns):
            raise ValueError(
                "Colonnes requises manquantes. Attendu: subject_id, charttime, itemid, valuenum, valueuom"
            )

        # ItemIDs correspondant aux constantes vitales
        keep_itemids = {220045, 220277, 220050, 220051, 223761, 220210}

        # Filtrage des lignes pertinentes
        df = df[df["itemid"].isin(keep_itemids)].copy()
        df = df[df["valuenum"].notna()].copy()

        # Conversion de charttime en datetime
        df["charttime"] = pd.to_datetime(df["charttime"], errors="coerce")
        df = df[df["charttime"].notna()].copy()

        # Normalisation des types numériques
        df["itemid"] = df["itemid"].astype("int64")
        df["valuenum"] = pd.to_numeric(df["valuenum"], errors="coerce")
        df = df[df["valuenum"].notna()].copy()

        # Tri par ordre chronologique
        df.sort_values("charttime", inplace=True)
        df.reset_index(drop=True, inplace=True)

        return df

    def map_itemid_to_vital_type(self, itemid: int) -> str:
        """
        Associe un itemid MIMIC à un type métier compréhensible.
        """
        mapping = {
            220045: "HR",          # Heart Rate
            220277: "SPO2",        # Oxygen saturation
            220050: "ABP_SYS",     # Systolic blood pressure
            220051: "ABP_MEAN",    # Mean blood pressure
            223761: "TEMP",        # Temperature
            220210: "RESP_RATE",   # Respiratory rate
        }
        return mapping.get(itemid, "HR")

    def create_vital_event(self, row: pd.Series) -> Dict:
        """
        Transforme une ligne pandas en événement métier prêt à être envoyé.
        """
        # Conversion du timestamp en millisecondes (epoch ms)
        event_time_ms = int(pd.Timestamp(row["charttime"]).timestamp() * 1000)
        vital_type = self.map_itemid_to_vital_type(int(row["itemid"]))

        # Gestion optionnelle de l'unité
        unit = None
        if pd.notna(row.get("valueuom")):
            unit = str(row["valueuom"])

        # Construction de l'événement
        return {
            "patient_id": str(int(row["subject_id"])),
            "event_time": event_time_ms,
            "vital_type": vital_type,
            "value": float(row["valuenum"]),
            "unit": unit,
            "device_id": None,
            "quality_flag": "GOOD",
        }

    def delivery_callback(self, err, msg):
        """
        Callback appelé après tentative d'envoi Kafka.
        """
        if err:
            logger.error("Erreur d'envoi: %s", err)
            self.errors += 1
        else:
            self.events_sent += 1
            if self.events_sent % 100 == 0:
                logger.info("%s evenements envoyes", self.events_sent)

    def _produce_event(self, event: Dict) -> None:
        """
        Envoie un événement vers Kafka.
        Utilise Avro si activé, sinon JSON.
        """
        key = event["patient_id"]

        if self.use_avro:
            # Envoi avec sérialisation Avro
            self.producer.produce(
                topic=self.topic,
                value=event,
                value_schema=self.value_schema,
                key=key,
                callback=self.delivery_callback,
            )
        else:
            # Envoi en JSON (bytes)
            payload = json.dumps(event).encode("utf-8")
            self.producer.produce(
                topic=self.topic,
                value=payload,
                key=key,
                callback=self.delivery_callback,
            )

        # Permet au producer de traiter les callbacks
        self.producer.poll(0)

    def run(self, speed: float = 1.0, duration: Optional[int] = None):
        """
        Lance la simulation.
        speed: multiplicateur de vitesse (2x = 2 fois plus rapide)
        duration: durée max en secondes
        """
        logger.info("Demarrage du simulateur (vitesse: %sx)", speed)

        df = self.load_data()
        if df.empty:
            logger.warning("Aucune donnee a envoyer")
            return

        logger.info("%s evenements charges", len(df))

        start_time = time.time()
        first_event_ts = float(df.iloc[0]["charttime"].timestamp())

        try:
            for _, row in df.iterrows():

                # Arrêt si durée max atteinte
                if duration is not None and (time.time() - start_time) >= duration:
                    logger.info("Duree max atteinte (%ss), arret du replay.", duration)
                    break

                event = self.create_vital_event(row)
                self._produce_event(event)

                # Calcul du délai simulé
                current_event_ts = float(pd.Timestamp(row["charttime"]).timestamp())
                simulated_elapsed = (current_event_ts - first_event_ts) / max(speed, 0.01)
                real_elapsed = time.time() - start_time

                # Sleep pour respecter la temporalité simulée
                sleep_for = simulated_elapsed - real_elapsed
                if sleep_for > 0:
                    time.sleep(min(sleep_for, 2.0))

        except KeyboardInterrupt:
            logger.info("Arret demande par l'utilisateur")

        finally:
            # Flush pour s'assurer que tous les messages sont envoyés
            if self.producer:
                self.producer.flush()

            # Statistiques finales
            elapsed = time.time() - start_time
            throughput = self.events_sent / elapsed if elapsed > 0 else 0.0

            logger.info("Statistiques finales:")
            logger.info("  - Evenements envoyes: %s", self.events_sent)
            logger.info("  - Erreurs: %s", self.errors)
            logger.info("  - Duree: %.2fs", elapsed)
            logger.info("  - Debit: %.2f evt/s", throughput)


@click.command()
@click.option("--bootstrap-servers", default="localhost:9092", help="Adresse des brokers Kafka")
@click.option("--schema-registry", default="http://localhost:8081", help="URL du Schema Registry")
@click.option("--topic", default="mimic-vitals", help="Nom du topic Kafka")
@click.option("--data-path", required=True, help="Chemin vers chartevents.csv")
@click.option("--speed", default=1.0, type=float, help="Multiplicateur de vitesse")
@click.option("--duration", default=None, type=int, help="Duree maximale en secondes")
def main(bootstrap_servers, schema_registry, topic, data_path, speed, duration):
    """
    Point d'entrée CLI du simulateur.
    """
    if not os.path.exists(data_path):
        logger.error("Fichier introuvable: %s", data_path)
        sys.exit(1)

    simulator = MimicSimulator(
        bootstrap_servers=bootstrap_servers,
        schema_registry_url=schema_registry,
        topic=topic,
        data_path=data_path,
    )
    simulator.run(speed=speed, duration=duration)


if __name__ == "__main__":
    main()