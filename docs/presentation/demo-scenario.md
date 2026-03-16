# Scénario Démo Reproductible (10 min)

## Préparation

1. Vérifier les pods:

```bash
kubectl get pods -A
```

2. Ouvrir les accès:

```bash
kubectl port-forward -n monitoring svc/grafana 3000:3000
kubectl port-forward -n monitoring svc/prometheus-server 9090:80
```

3. Lancer le simulateur (ou relancer si déjà prêt):

```bash
python apps/simulator/producer.py --bootstrap-servers localhost:9092 --data-path data/processed/vitals_clean.csv --speed 20 --duration 60
```

## Déroulé live

1. Montrer l'architecture et les composants `Running`.
2. Montrer les topics/lag côté Kafka.
3. Montrer l'évolution des métriques Grafana (throughput, lag, alertes).
4. Déclencher une condition critique (SPO2<90) dans le flux.
5. Montrer l'effet sur dashboard + alerting Prometheus.
6. Montrer un exemple de ligne enrichie (`llm_status=ok` ou `fallback`) dans les logs/sink.

## Résultats attendus

- Flux ingéré en continu.
- Dashboard mis à jour en temps réel.
- Alerte visible sur condition critique.
- Pipeline reste stable même si LLM ralentit (fallback).
