#!/usr/bin/env bash
set -euo pipefail

CLUSTER_NAME="${CLUSTER_NAME:-healthstream}"

echo "[1/7] Vérification des prérequis"
command -v kind >/dev/null
command -v kubectl >/dev/null
command -v helm >/dev/null

echo "[2/7] Cluster kind"
if kind get clusters | grep -q "^${CLUSTER_NAME}$"; then
  echo "Cluster ${CLUSTER_NAME} déjà présent"
else
  kind create cluster --name "${CLUSTER_NAME}"
fi

echo "[3/7] Namespaces + quotas"
kubectl apply -f infra/k8s/namespaces.yaml

echo "[4/7] Strimzi operator"
helm repo add strimzi https://strimzi.io/charts/ || true
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts/ || true
helm repo add grafana https://grafana.github.io/helm-charts || true
helm repo update

helm upgrade --install strimzi-operator strimzi/strimzi-kafka-operator \
  -n data \
  -f infra/helm/kafka-values.yaml
kubectl rollout status deployment/strimzi-cluster-operator -n data --timeout=300s

echo "[5/7] Cluster Kafka + topic"
kubectl apply -f infra/k8s/kafka-strimzi.yaml
kubectl wait kafka/icu-kafka -n data --for=condition=Ready --timeout=600s

kubectl exec -n data icu-kafka-dual-role-0 -- bash -lc "
  /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 \
  --create --if-not-exists --topic mimic-vitals --partitions 3 \
  --replication-factor 1 \
  --config max.message.bytes=1048588 \
  --config retention.ms=7200000 \
  --config compression.type=lz4 \
  --config min.insync.replicas=1
"

echo "[6/7] Observabilité"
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

echo "[7/7] État final"
kubectl get pods,svc -n data
kubectl get kafka,kafkanodepool,kafkatopic -n data || true
kubectl get pods,svc -n monitoring

echo
echo "Déploiement terminé."
echo "Accès Grafana: kubectl port-forward -n monitoring svc/grafana 3000:3000"
echo "Accès Prometheus: kubectl port-forward -n monitoring svc/prometheus-server 9090:80"
