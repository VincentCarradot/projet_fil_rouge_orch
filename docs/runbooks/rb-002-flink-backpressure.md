# RB-002 : Backpressure Flink / Checkpoints lents

**Catégorie** : Incident  
**Sévérité** : P1-High  
**Temps de résolution estimé** : 30 minutes  
**Dernière mise à jour** : 2026-02-26

## Symptômes

- Checkpoints expirent ou échouent.
- Latence E2E p99 augmente fortement.

## Impact

- **Utilisateurs affectés** : Tous
- **Services affectés** : Pipeline de traitement
- **Perte de données** : Possible en cas d'arrêt brutal
- **Dégradation de performance** : Oui

## Diagnostic

```bash
kubectl logs -n data deploy/flink-job --tail=300
kubectl top pods -n data
kubectl get events -n data --sort-by=.metadata.creationTimestamp
```

## Résolution

1. Réduire la pression via throughput simulateur.
2. Vérifier disponibilité Ollama (source de latence).
3. Ajuster timeout/restart et redéployer le job.

```bash
kubectl rollout restart deployment/flink-job -n data
```

## Validation

- Checkpoints redeviennent réguliers.
- p99 revient dans la cible (< 500ms hors LLM, p95 < 2s avec LLM).

## Prévention

- Surveiller `fallback` LLM et latence async.
- Conserver des limites de batch ClickHouse raisonnables (500-1000).
