# ADR-002 : Garantir Exactly-Once via Checkpointing Flink

**Date** : 2026-02-26  
**Statut** : Accepté  
**Décideurs** : Équipe HealthStream  
**Tags** : flink, reliability, data-quality

## Contexte

Le pipeline ICU doit éviter les doublons/pertes lors des redémarrages. Les SLO imposent un traitement fiable sous charge.

## Décision

**Nous avons décidé d'activer le mode `EXACTLY_ONCE` avec checkpointing périodique et redémarrage contrôlé.**

## Options Considérées

### Option 1 : At-least-once

**Avantages** : configuration simple.  
**Inconvénients** : doublons probables côté analytics.

### Option 2 : Aucun checkpoint

**Avantages** : overhead faible.  
**Inconvénients** : pertes de progression à la moindre panne.

### Option 3 : Exactly-once + checkpoints (retenue)

**Avantages** : cohérence des résultats et meilleure résilience.  
**Inconvénients** : overhead CPU/IO du snapshot.

## Justification

Le compromis coût/performance reste acceptable pour un environnement local, avec un fort gain de robustesse fonctionnelle.

## Conséquences

### Positives

- Réduction des incohérences de données.
- Reprise contrôlée après incident.

### Négatives

- Latence potentiellement plus élevée pendant checkpoint.

## Implémentation

- `apps/flink/job-config.yaml`
- `apps/flink/src/main/java/com/healthstream/flink/StreamingJob.java`

## Références

- https://nightlies.apache.org/flink/flink-docs-release-1.18/docs/ops/state/checkpoints/
