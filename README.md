# 🏥 HealthStream ICU Monitor - Projet Fil Rouge

## Formation M2 Data Engineering - Jours 7, 8, 9

**Durée totale** : 18 heures (14h + 4h)  
**Mode** : Hackathon / Projet en équipe  
**Livraison** : Présentation finale avec démo live (20 min)

---

## 📋 Contexte du Projet

### La Problématique ICU (Intensive Care Unit)

Dans un service de réanimation, **les décisions critiques se prennent en quelques secondes**. Les systèmes actuels souffrent de :

- **Volume massif** : Des milliers de points de données vitaux par patient/heure (HR, SPO2, BP)
- **Latence critique** : Le traitement par lots (batch) retarde la détection des arrêts cardiaques ou hypoxies
- **Données hétérogènes** : Absence de standardisation entre les moniteurs et les dossiers patients (EHR)

**Impact actuel** : ~5-10 minutes de délai moyen de détection avec les systèmes legacy

### Votre Mission

Développer une **plateforme de monitoring temps réel** pour détecter les anomalies critiques et alerter le personnel soignant quasi-instantanément.

---

## 🎯 Objectifs Pédagogiques

À l'issue de ce projet, vous serez capable de :

1. ✅ Déployer une infrastructure **Kubernetes production-ready** en local
2. ✅ Implémenter un pipeline de **streaming temps réel** avec Apache Kafka et Flink
3. ✅ Garantir la **fiabilité des données** avec Exactly-once semantics
4. ✅ Intégrer un **LLM local** (Ollama) pour l'enrichissement intelligent
5. ✅ Mettre en place une **observabilité complète** (Metrics, Logs, Traces)
6. ✅ Respecter les **contraintes de performance** (SLOs)
7. ✅ Appliquer les bonnes pratiques **Green IT & FinOps**

---

## 🏗️ Architecture Cible

```
┌─────────────────┐      ┌──────────────┐      ┌─────────────────┐      ┌──────────────┐
│   MIMIC-IV      │      │    Apache    │      │  Apache Flink   │      │  ClickHouse  │
│   Simulator     │─────▶│    Kafka     │─────▶│  Stream Proc.   │─────▶│   (OLAP)     │
│  (Python)       │      │  3 partitions│      │  + LLM Enrich   │      │              │
└─────────────────┘      └──────────────┘      └─────────────────┘      └──────────────┘
     200 evt/s                 Topic:                Windowing                  Table:
   Avro Binary            mimic-vitals           Tumbling 30s            vitals_metrics
                                                                                  │
                                                                                  ▼
                                                                          ┌──────────────┐
                                                                          │   Grafana    │
                                                                          │  Dashboards  │
                                                                          │  + Alerting  │
                                                                          └──────────────┘
```

### Stack Technologique Imposée

| Composant | Technologie | Version | Rôle |
|-----------|-------------|---------|------|
| **Orchestration** | Kubernetes (Kind/Minikube) | v1.27+ | Infrastructure locale |
| **Message Broker** | Apache Kafka | v3.6+ | Ingestion streaming |
| **Stream Processing** | Apache Flink | v1.18+ | Traitement temps réel |
| **Analytics Store** | ClickHouse | Latest | Stockage OLAP |
| **LLM Local** | Ollama (Mistral 7B) | Latest | Enrichissement IA |
| **Observabilité** | Prometheus + Grafana | Latest | Monitoring & Viz |
| **Data Contracts** | Apache Avro | Latest | Sérialisation binaire |

---

## 📊 Dataset : MIMIC-IV Demo

**Source officielle** : [PhysioNet MIMIC-IV Demo](https://physionet.org/content/mimic-iv-demo/2.2/)

### Caractéristiques

- Dataset clinique **réel et dé-identifié** (HIPAA compliant)
- **100 patients** en version démo
- Données du Beth Israel Deaconess Medical Center
- Tables principales :
  - `icu.chartevents` : Signes vitaux horodatés
  - `hosp.labevents` : Résultats biologiques

### Métriques à Monitorer

| Métrique | Code MIMIC | Unité | Seuil Critique | Action |
|----------|------------|-------|----------------|--------|
| **Fréquence Cardiaque** | 220045 | bpm | > 120 | Alerte Tachycardie |
| **Saturation O2** | 220277 | % | < 90 | Alerte Hypoxie |
| **Pression Artérielle** | 220050 | mmHg | < 90 | Alerte Hypotension |

### Instructions de Téléchargement

Voir le fichier `DATASET_INSTRUCTIONS.md` pour obtenir le dataset MIMIC-IV.

---

## 📅 Planning des 3 Jours

### 🔵 JOUR 7 : Fondations & Ingestion (7h)

**Objectif** : Infrastructure K8s + Kafka + Simulateur fonctionnel

#### Jalons Clés

1. **Setup Infrastructure** (2h)
   - Cluster K8s (Kind/Minikube)
   - Namespaces & Secrets
   - Docker Images Pull

2. **Déploiement Kafka** (1.5h)
   - Helm Install (Strimzi/Bitnami)
   - Topic Creation (3 partitions)
   - Schema Registry Setup

3. **Ingestion Simulator** (2h)
   - Python Producer Script
   - MIMIC-IV Parsing (Pandas)
   - Avro Serialization

4. **Observabilité Base** (1.5h)
   - Prometheus + Grafana
   - Kafka Exporter Metrics
   - Dashboard "Ingestion Health"

#### Livrables Jour 7

**Branch Git** : `feature/j7-ingestion`

| Fichier | Description | Statut |
|---------|-------------|--------|
| `infra/k8s/namespaces.yaml` | Namespaces (data, obs) et Quotas | ☐ |
| `infra/helm/kafka-values.yaml` | Topic 'mimic-vitals' (3 partitions, RF=1) | ☐ |
| `Makefile` / `setup.sh` | Automatisation du déploiement | ☐ |
| `schemas/avro/vitals.avsc` | Schémas Avro validés | ☐ |
| `apps/simulator/producer.py` | Lecteur CSV MIMIC avec replay temps réel | ☐ |
| `apps/simulator/Dockerfile` | Image optimisée (python:slim) | ☐ |
| `infra/helm/observability/` | Prometheus & Grafana accessibles | ☐ |
| `dashboards/kafka-health.json` | Métriques : Throughput, Lag, Brokers | ☐ |

---

### 🟢 JOUR 8 : Traitement & Intelligence (7h)

**Objectif** : Flink Job + Enrichissement LLM + Analytics

#### Jalons Clés

1. **Job Flink Core** (2h)
   - Parsing JSON/Avro
   - Windowing (Tumbling/Sliding)
   - Agrégations Métriques (Avg/Max)

2. **Enrichissement LLM** (2h)
   - Ollama Async I/O
   - Gestion Timeout & Retry
   - Prompt Engineering Santé

3. **Sink Analytique** (1.5h)
   - Schéma Tables & Vues (ClickHouse)
   - Batch Insert Optimisé

4. **Alerting & Tests** (1.5h)
   - Règles Alerting (Prometheus)
   - Tests de Charge (k6)
   - Validation KPI Latence

#### Livrables Jour 8

**Branch Git** : `feature/j8-processing`

| Fichier | Description | Statut |
|---------|-------------|--------|
| `apps/flink/job-config.yaml` | Exactly-once activé, Checkpointing | ☐ |
| `apps/flink/src/functions/LlmAsyncFunction.java` | Appels asynchrones non-bloquants | ☐ |
| `apps/flink/src/StreamingJob.java` | Gestion backpressure et mémoire | ☐ |
| `apps/flink/src/utils/Resilience.java` | Timeout (1.2s) & Circuit Breaker | ☐ |
| `infra/clickhouse/init.sql` | Tables optimisées (MergeTree) | ☐ |
| `dashboards/icu-monitor.json` | Vue temps réel patients (HR, SPO2) | ☐ |
| `apps/flink/src/sinks/ClickHouseSink.java` | Écriture batch (500-1000 records) | ☐ |
| `infra/prometheus/alerts.yml` | Alertes critiques (SPO2<90, HR>120) | ☐ |

---

### 🟡 JOUR 9 : Finalisation & Démo (4h)

**Objectif** : Stabilisation + Validation SLOs + Présentation

#### Jalons Clés

1. **Stabilisation** (1.5h)
   - Tuning Parallélisme Flink
   - Ajustement Fenêtres
   - Optimisation Batch Sink

2. **Sécurité & RGPD** (1h)
   - Audit Secrets K8s/Vault
   - Vérification RBAC
   - Data Minimization Check

3. **Validation SLOs** (1h)
   - Vérification p99 Latency
   - Contrôle Lag Consumer
   - Taux d'erreurs < 1%

4. **Release & Démo** (0.5h)
   - Répétition Démo Live
   - Tag Git Release v1.0
   - Freeze Environnement

---

## 🎯 SLOs (Service Level Objectives)

Votre solution **DOIT** respecter les contraintes suivantes :

| Métrique | Cible | Critique |
|----------|-------|----------|
| **Latence E2E (p99)** | < 500ms | ✅ Obligatoire |
| **Latence avec LLM (p95)** | < 2s | ✅ Obligatoire |
| **Consumer Lag Kafka** | < 1000 messages | ✅ Obligatoire |
| **Taux d'erreur global** | < 1% | ✅ Obligatoire |
| **Throughput** | > 200 evt/s | ✅ Obligatoire |
| **Disponibilité** | ≥ 99% | ⚠️ Recommandé |

---

## 📦 Livrables Finaux

### 1. Repository Git Structuré

```
healthstream-icu-monitor/
├── apps/                    # Applications (Simulator, Flink Job)
├── infra/                   # Infrastructure as Code (K8s, Helm)
├── schemas/                 # Data Contracts (Avro)
├── dashboards/              # Dashboards Grafana (JSON)
├── docs/                    # Documentation
│   ├── adr/                # Architecture Decision Records
│   ├── runbooks/           # Procédures opérationnelles
│   └── presentation/       # Support de présentation
├── tests/                   # Tests (load, chaos)
├── Makefile                 # Automatisation
└── README.md
```

### 2. Documentation Technique

- ✅ **README.md** : Vue d'ensemble, Quick Start
- ✅ **ADRs** : Justification des choix techniques (minimum 3)
- ✅ **Runbooks** : Procédures de résolution d'incidents (minimum 3)
- ✅ **Schémas Avro** : Data contracts documentés

### 3. Code Source Commenté

- ✅ Simulateur Python avec gestion d'erreurs
- ✅ Job Flink avec Exactly-once semantics
- ✅ Fonction LLM Async avec Circuit Breaker
- ✅ Sink ClickHouse optimisé (batch insert)

### 4. Dashboards & Alerting

- ✅ Dashboard Kafka Health (Jour 7)
- ✅ Dashboard ICU Monitor (Jour 8)
- ✅ Règles d'alerting Prometheus (minimum 4 alertes)

### 5. Support de Présentation

- ✅ Slides (PDF ou PowerPoint) : 15-20 diapositives
- ✅ Démo live fonctionnelle (10 min)
- ✅ Scénario de démo reproductible

---

## 🎤 Présentation Finale (20 min)

### Format de la Soutenance

| Section | Durée | Contenu |
|---------|-------|---------|
| **Contexte & Enjeux** | 3 min | Problématique santé, objectifs |
| **Architecture Technique** | 5 min | Diagramme flux, choix stack |
| **Démo Live** | 10 min | Execution pipeline, Logs, Alertes |
| **Résultats & KPIs** | 2 min | Mesures performance, bilan |
| **Session Q&A** | 10-15 min | Questions du jury |

### Exigences Démo Live

| Critère | Exigence | Priorité |
|---------|----------|----------|
| **Environnement** | Cluster Local (Kind/Minikube) | ✅ Obligatoire |
| **Observabilité** | Logs & Metrics visibles en temps réel | ✅ Critique |
| **Scénario** | Trigger d'une alerte (ex: SPO2 < 90%) | ✅ Validant |

⚠️ **Pas d'enregistrement vidéo** : La démo doit être **live** (sauf backup ultime)

---

## 📊 Grille d'Évaluation (100 points)

| Critère | Points | Description |
|---------|--------|-------------|
| **Implémentation & Code** | 25 | Clean Code, Tests, Résilience, Gestion d'erreurs |
| **Architecture & Design** | 20 | Clarté, Découplage, Patterns, Pertinence des choix (ADR) |
| **Ops & Observabilité** | 20 | Monitoring complet, Dashboards pertinents, Alerting fonctionnel |
| **Performance & KPIs** | 15 | Respect des SLOs (Latence, Lag, Throughput) |
| **Sécurité & Conformité** | 10 | Gestion Secrets, RBAC, Data Contracts, Confidentialité |
| **Green IT & FinOps** | 5 | Efficience ressources (CPU/RAM), Optimisations |
| **Présentation & Démo** | 5 | Clarté du discours, Qualité démo live, Réponses Q&A |

**Seuil de validation** : 70/100  
**Mention Bien** : 85/100

---

## 🔧 Prérequis Techniques

### Logiciels Requis

- **Docker Desktop** v24+ (ou Colima)
- **Kind** ou **Minikube** v1.27+
- **kubectl** (client Kubernetes)
- **helm** v3+ (package manager K8s)
- **Python** 3.10+
- **Java** 17 (JDK)
- **Maven** 3.8+ (ou Gradle)
- **k6** (tests de charge - optionnel)

### Ressources Hardware

- **CPU** : Minimum 4 vCPUs dédiés à Docker
- **RAM** : 8-12 Go libres recommandés
- **Disk** : 20 Go d'espace libre

### Ports à Réserver

| Port | Service | Usage |
|------|---------|-------|
| 3000 | Grafana | Dashboards |
| 9090 | Prometheus | Metrics |
| 8123 | ClickHouse | HTTP API |
| 9000 | ClickHouse | TCP Native |
| 8080 | Kafka UI | Monitoring (optionnel) |

---

## 📚 Ressources Documentaires

### Documentation Officielle

- [MIMIC-IV Documentation](https://mimic.mit.edu/docs/iv/)
- [Apache Kafka Documentation](https://kafka.apache.org/documentation/)
- [Apache Flink Documentation](https://nightlies.apache.org/flink/flink-docs-release-1.18/)
- [ClickHouse SQL Reference](https://clickhouse.com/docs/en/sql-reference/)
- [Prometheus Alerting Rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)
- [Grafana Dashboard Guide](https://grafana.com/docs/grafana/latest/dashboards/)

### Tutoriels & Guides

- [Flink Exactly-Once Semantics](https://flink.apache.org/features/2018/03/01/end-to-end-exactly-once-apache-flink.html)
- [Kafka Performance Tuning](https://kafka.apache.org/documentation/#producerconfigs)
- [ClickHouse MergeTree Engines](https://clickhouse.com/docs/en/engines/table-engines/mergetree-family/)

### Datasets & Exemples

- [PhysioNet MIMIC-IV Demo](https://physionet.org/content/mimic-iv-demo/2.2/)
- [Kaggle MIMIC-IV Clinical Database](https://www.kaggle.com/datasets/maalona/mimic-iv-clinical-database)

---

## ⚠️ Contraintes & Règles

### Contraintes Techniques

1. ✅ **Toutes les technologies de la stack sont imposées** (pas de substitution)
2. ✅ **Déploiement local obligatoire** (Kind/Minikube, pas de cloud)
3. ✅ **Dataset MIMIC-IV Demo uniquement** (pas d'autres sources)
4. ✅ **Exactly-once semantics requis** (Flink)
5. ✅ **Avro pour la sérialisation** (pas de JSON en production)

### Règles de Sécurité

1. ⚠️ **Ne JAMAIS committer de secrets** (.env, credentials, keys)
2. ⚠️ **Utiliser Kubernetes Secrets** pour les credentials
3. ⚠️ **Données dé-identifiées uniquement** (MIMIC-IV compliant)
4. ⚠️ **RBAC activé** sur le cluster K8s

### Bonnes Pratiques

1. ✅ Commits Git fréquents avec messages conventionnels
2. ✅ Code commenté et documenté
3. ✅ Tests unitaires (coverage > 80% recommandé)
4. ✅ Gestion d'erreurs robuste (try/catch, retry logic)
5. ✅ Logs structurés (JSON format)

---

## 🆘 Support & Aide

### En Cas de Blocage

1. **Consulter la documentation officielle** des outils
2. **Vérifier les logs** (kubectl logs, docker logs)
3. **Utiliser les runbooks** (docs/runbooks/)
4. **Demander de l'aide au formateur**

### Commandes de Debug Utiles

```bash
# Vérifier l'état des pods
kubectl get pods -A

# Voir les logs d'un pod
kubectl logs -f <pod-name> -n <namespace>

# Décrire un pod (events)
kubectl describe pod <pod-name> -n <namespace>

# Port-forward pour accéder à un service
kubectl port-forward svc/<service-name> <local-port>:<remote-port> -n <namespace>

# Vérifier les topics Kafka
kubectl exec -n data kafka-0 -- kafka-topics.sh --bootstrap-server localhost:9092 --list

# Tester la connexion ClickHouse
kubectl exec -n data clickhouse-0 -- clickhouse-client --query "SELECT 1"
```

---

## 🚀 Quick Start

### Étape 1 : Cloner le Starter Template

```bash
git clone <url-du-repo-starter>
cd healthstream-icu-monitor
```

### Étape 2 : Télécharger le Dataset

Suivre les instructions dans `DATASET_INSTRUCTIONS.md`

### Étape 3 : Vérifier les Prérequis

```bash
make check-prerequisites
```

### Étape 4 : Créer le Cluster K8s

```bash
make create-cluster
```

### Étape 5 : Déployer Kafka

```bash
make deploy-kafka
```

### Étape 6 : Développer le Simulateur

Voir `apps/simulator/README.md` pour les instructions détaillées.

---

## 📝 Checklist de Validation

## 🟡 Implémentation Jour 9 (Finalisation)

Les artefacts suivants couvrent les 4 jalons du Jour 9 :

- **Stabilisation**
  - `apps/flink/job-config.yaml` (parallelism=2, batch sink=750)
  - `apps/flink/src/main/java/com/healthstream/flink/StreamingJob.java` (restart strategy, async capacity, batch sink)
- **Sécurité & RGPD**
  - `scripts/security_audit.ps1`
  - `docs/runbooks/rb-001-kafka-consumer-lag.md`
  - `docs/runbooks/rb-002-flink-backpressure.md`
  - `docs/runbooks/rb-003-security-secret-leak.md`
- **Validation SLOs**
  - `scripts/validate_slos.ps1`
- **Release & Démo**
  - `docs/release/release-v1.0-checklist.md`
  - `docs/presentation/demo-scenario.md`
  - `docs/adr/001-strimzi-kraft.md`
  - `docs/adr/002-flink-exactly-once.md`
  - `docs/adr/003-llm-async-resilience.md`

### Commandes Jour 9

```bash
# Audit sécurité
make security-audit

# Validation SLOs pragmatique (fallback metrics)
make validate-slos

# Validation SLOs stricte (healthstream_* obligatoires)
make validate-slos-strict
```

Avant la présentation finale, vérifiez que :

### Infrastructure

- [ ] Cluster K8s démarré et accessible
- [ ] Tous les pods sont en état `Running`
- [ ] Namespaces créés (data, monitoring, ai-ml)
- [ ] Secrets configurés (pas de credentials en clair)

### Pipeline de Données

- [ ] Kafka topic créé (3 partitions)
- [ ] Schema Registry opérationnel
- [ ] Simulateur envoie des données (200 evt/s)
- [ ] Job Flink consomme et traite les messages
- [ ] ClickHouse reçoit les données enrichies

### Observabilité

- [ ] Prometheus collecte les métriques
- [ ] Grafana accessible (http://localhost:3000)
- [ ] Dashboard Kafka Health fonctionnel
- [ ] Dashboard ICU Monitor fonctionnel
- [ ] Alertes configurées et testées

### Performance

- [ ] Latence E2E < 500ms (p99)
- [ ] Consumer Lag < 1000 messages
- [ ] Taux d'erreur < 1%
- [ ] Throughput > 200 evt/s

### Documentation

- [ ] README.md complet
- [ ] Minimum 3 ADRs rédigés
- [ ] Minimum 3 Runbooks créés
- [ ] Schémas Avro documentés
- [ ] Support de présentation prêt

### Démo

- [ ] Scénario de démo testé et reproductible
- [ ] Trigger d'alerte fonctionnel (SPO2 < 90%)
- [ ] Logs visibles en temps réel
- [ ] Métriques Grafana à jour

---

## 🎓 Conseils du Formateur

### Gestion du Temps

- **Jour 7** : Focalisez-vous sur l'infrastructure et l'ingestion. Ne passez pas trop de temps sur les détails.
- **Jour 8** : Le job Flink est le cœur du projet. Commencez simple, puis ajoutez l'enrichissement LLM.
- **Jour 9** : Réservez du temps pour la répétition de la démo et les ajustements de dernière minute.

### Pièges à Éviter

1. ❌ **Ne pas tester régulièrement** : Validez chaque composant avant de passer au suivant
2. ❌ **Négliger l'observabilité** : Les logs et métriques sont essentiels pour le debug
3. ❌ **Optimisation prématurée** : Faites fonctionner le pipeline avant d'optimiser
4. ❌ **Ignorer les SLOs** : Mesurez la latence et le lag dès le début

### Points d'Attention

- **Exactly-once semantics** : Configurez correctement le checkpointing Flink
- **Backpressure** : Surveillez la mémoire et ajustez le parallélisme
- **Timeouts LLM** : Implémentez un Circuit Breaker pour éviter les blocages
- **Batch Insert** : Optimisez les écritures ClickHouse (500-1000 records par batch)

---

## 📞 Contact

**Formateur** : [Votre Nom]  
**Email** : [votre.email@ynov.com]  
**Slack** : #healthstream-project

---

**Bon courage et bon hackathon ! 🚀**
