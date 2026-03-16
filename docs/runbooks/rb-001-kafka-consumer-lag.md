# RB-001 : Consumer Lag Kafka élevé

**Catégorie** : Incident  
**Sévérité** : P1-High  
**Temps de résolution estimé** : 20 minutes  
**Dernière mise à jour** : 2026-02-26

## Symptômes

- Le dashboard Kafka Health montre une montée continue du lag.
- Le consumer Flink est en retard par rapport au producteur.

## Impact

- **Utilisateurs affectés** : Certains
- **Services affectés** : Ingestion et analytics temps réel
- **Perte de données** : Non
- **Dégradation de performance** : Oui

## Diagnostic

```bash
kubectl get pods -n data
kubectl logs -n data deploy/flink-job --tail=200
kubectl exec -n data icu-kafka-dual-role-0 -- bash -lc "/opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 --describe --group flink-vitals-consumer"
```

## Résolution

1. Vérifier le parallélisme Flink et augmenter si nécessaire.
2. Vérifier le batch sink ClickHouse (taille et flush).
3. Relancer le job Flink si blocage constaté.

```bash
kubectl rollout restart deployment/flink-job -n data
```

## Validation

- Le lag redescend sous `1000` messages.
- Les dashboards se stabilisent en moins de 10 minutes.

## Prévention

- Ajuster le parallélisme et la capacité async selon charge.
- Garder une alerte proactive sur le lag.
