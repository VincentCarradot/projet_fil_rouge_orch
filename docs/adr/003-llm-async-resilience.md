# ADR-003 : Appel LLM asynchrone avec fallback et circuit breaker

**Date** : 2026-02-26  
**Statut** : Accepté  
**Décideurs** : Équipe HealthStream  
**Tags** : resilience, llm, latency

## Contexte

L'enrichissement LLM peut être lent ou indisponible. Le pipeline principal ne doit pas se bloquer.

## Décision

**Nous avons décidé d'utiliser un enrichissement asynchrone avec timeout (~1.2s), fallback (`llm_status=fallback`) et circuit breaker.**

## Options Considérées

### Option 1 : Appels bloquants synchrones

**Avantages** : code simple.  
**Inconvénients** : backpressure forte, risque de blocage global.

### Option 2 : Supprimer l'enrichissement LLM

**Avantages** : latence minimale.  
**Inconvénients** : perte d'intelligence métier.

### Option 3 : Async + fallback + circuit breaker (retenue)

**Avantages** : robustesse, dégradation contrôlée, maintien du flux.  
**Inconvénients** : complexité de supervision plus élevée.

## Justification

Cette stratégie protège les SLO tout en conservant la valeur métier de l'enrichissement quand le service est disponible.

## Conséquences

### Positives

- Pipeline non bloquant.
- Comportement explicite en mode dégradé.

### Négatives

- Besoin de monitorer `llm_status=fallback`.

## Implémentation

- `apps/flink/src/main/java/com/healthstream/flink/functions/LlmAsyncFunction.java`
- `apps/flink/src/main/java/com/healthstream/flink/utils/Resilience.java`

## Références

- https://nightlies.apache.org/flink/flink-docs-release-1.18/docs/dev/datastream/operators/asyncio/
