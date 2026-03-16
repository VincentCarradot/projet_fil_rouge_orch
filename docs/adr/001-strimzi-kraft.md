# ADR-001 : Standardiser Kafka via Strimzi en mode KRaft minimal

**Date** : 2026-02-26  
**Statut** : Accepté  
**Décideurs** : Équipe HealthStream  
**Tags** : architecture, kafka, operations

## Contexte

Le projet doit rester déployable localement (Kind) avec un coût opérationnel faible, tout en conservant une API Kafka stable pour Flink et le simulateur.

## Décision

**Nous avons décidé d'utiliser Strimzi pour gérer Kafka en mode KRaft avec une configuration minimale multi-service.**

## Options Considérées

### Option 1 : Kafka manuel (manifests maison)

**Avantages** : contrôle total.  
**Inconvénients** : maintenance élevée, risques de configuration.

### Option 2 : Bitnami Kafka Chart

**Avantages** : rapide à démarrer.  
**Inconvénients** : moins aligné avec les CRDs opérateur et workflows Kubernetes natifs.

### Option 3 : Strimzi Operator (retenue)

**Avantages** : CRDs stables, opérations simplifiées, bonne lisibilité des ressources Kafka.  
**Inconvénients** : dépendance à l'opérateur.

## Justification

Strimzi réduit le risque d'erreurs opérationnelles et facilite le debugging via des objets Kubernetes dédiés (`Kafka`, `KafkaNodePool`, `KafkaTopic`).

## Conséquences

### Positives

- Déploiement reproductible en local.
- Maintenance simplifiée côté cluster.

### Négatives

- Cycle de version lié à Strimzi.

## Implémentation

- `infra/k8s/kafka-strimzi.yaml`
- `infra/helm/kafka-values.yaml`

## Références

- https://strimzi.io/docs/operators/latest/full/configuring
