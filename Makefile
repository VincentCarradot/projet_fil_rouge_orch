SHELL := /bin/bash

CLUSTER_NAME ?= healthstream

.PHONY: help check-prerequisites create-cluster namespaces \
	deploy-strimzi-operator deploy-kafka deploy-topic \
	deploy-observability deploy-all status logs-monitoring \
	port-forward-prometheus port-forward-grafana \
	security-audit validate-slos validate-slos-strict

help:
	@echo "Targets disponibles:"
	@echo "  check-prerequisites  - Vérifie kind/kubectl/helm"
	@echo "  create-cluster       - Crée le cluster kind ($(CLUSTER_NAME)) si absent"
	@echo "  namespaces           - Applique namespaces + quotas"
	@echo "  deploy-kafka         - Déploie Strimzi operator + Kafka"
	@echo "  deploy-topic         - Crée le topic mimic-vitals"
	@echo "  deploy-observability - Déploie Kafka exporter + Prometheus + Grafana + dashboard"
	@echo "  deploy-all           - Tout déployer de bout en bout"
	@echo "  status               - Affiche l'état des composants"
	@echo "  logs-monitoring      - Pods monitoring"
	@echo "  port-forward-prometheus - Accès Prometheus localhost:9090"
	@echo "  port-forward-grafana    - Accès Grafana localhost:3000"
	@echo "  security-audit       - Audit sécurité/RBAC/RGPD rapide"
	@echo "  validate-slos        - Validation SLO pragmatique (fallback autorisé)"
	@echo "  validate-slos-strict - Validation SLO stricte (metrics healthstream_* requises)"

check-prerequisites:
	@command -v kind >/dev/null || (echo "kind manquant" && exit 1)
	@command -v kubectl >/dev/null || (echo "kubectl manquant" && exit 1)
	@command -v helm >/dev/null || (echo "helm manquant" && exit 1)
	@echo "Prérequis OK"

create-cluster: check-prerequisites
	@if kind get clusters | grep -q "^$(CLUSTER_NAME)$$"; then \
		echo "Cluster $(CLUSTER_NAME) déjà présent"; \
	else \
		kind create cluster --name $(CLUSTER_NAME); \
	fi
	@kubectl cluster-info --context kind-$(CLUSTER_NAME) >/dev/null
	@echo "Cluster kind-$(CLUSTER_NAME) prêt"

namespaces:
	kubectl apply -f infra/k8s/namespaces.yaml

deploy-strimzi-operator:
	helm repo add strimzi https://strimzi.io/charts/ || true
	helm repo update
	helm upgrade --install strimzi-operator strimzi/strimzi-kafka-operator \
		-n data \
		-f infra/helm/kafka-values.yaml
	kubectl rollout status deployment/strimzi-cluster-operator -n data --timeout=300s

deploy-kafka: namespaces deploy-strimzi-operator
	kubectl apply -f infra/k8s/kafka-strimzi.yaml
	kubectl wait kafka/icu-kafka -n data --for=condition=Ready --timeout=600s

deploy-topic:
	kubectl exec -n data icu-kafka-dual-role-0 -- bash -lc "\
		/opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 \
		--create --if-not-exists --topic mimic-vitals --partitions 3 \
		--replication-factor 1 \
		--config max.message.bytes=1048588 \
		--config retention.ms=7200000 \
		--config compression.type=lz4 \
		--config min.insync.replicas=1"
	kubectl exec -n data icu-kafka-dual-role-0 -- bash -lc "\
		/opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 \
		--describe --topic mimic-vitals"

deploy-observability: namespaces
	helm repo add prometheus-community https://prometheus-community.github.io/helm-charts || true
	helm repo add grafana https://grafana.github.io/helm-charts || true
	helm repo update
	helm upgrade --install kafka-exporter prometheus-community/prometheus-kafka-exporter \
		-n monitoring \
		-f infra/helm/observability/kafka-exporter-values.yaml
	helm upgrade --install prometheus prometheus-community/prometheus \
		-n monitoring \
		-f infra/helm/observability/prometheus-values.yaml
	helm upgrade --install grafana grafana/grafana \
		-n monitoring \
		-f infra/helm/observability/grafana-values.yaml
	kubectl apply -f infra/k8s/monitoring-dashboards.yaml
	kubectl rollout status deployment/kafka-exporter-prometheus-kafka-exporter -n monitoring --timeout=300s
	kubectl rollout status deployment/prometheus-server -n monitoring --timeout=300s
	kubectl rollout status deployment/grafana -n monitoring --timeout=300s

deploy-all: create-cluster namespaces deploy-kafka deploy-topic deploy-observability status
	@echo "Déploiement complet terminé"

status:
	@echo "=== NAMESPACES ==="
	kubectl get ns
	@echo
	@echo "=== DATA ==="
	kubectl get pods,svc -n data
	kubectl get kafka,kafkanodepool,kafkatopic -n data || true
	@echo
	@echo "=== MONITORING ==="
	kubectl get pods,svc -n monitoring

logs-monitoring:
	kubectl get pods -n monitoring -o wide

port-forward-prometheus:
	kubectl port-forward -n monitoring svc/prometheus-server 9090:80

port-forward-grafana:
	kubectl port-forward -n monitoring svc/grafana 3000:3000

security-audit:
	powershell -ExecutionPolicy Bypass -File scripts/security_audit.ps1

validate-slos:
	powershell -ExecutionPolicy Bypass -File scripts/validate_slos.ps1

validate-slos-strict:
	powershell -ExecutionPolicy Bypass -File scripts/validate_slos.ps1 -Strict
