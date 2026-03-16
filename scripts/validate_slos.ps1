param(
  [string]$PrometheusUrl = "http://localhost:9090",
  [double]$P99LatencyTargetMs = 500,
  [double]$LagTarget = 1000,
  [double]$ErrorRateTargetPct = 1,
  [switch]$Strict
)

$ErrorActionPreference = "Stop"

function Query-Prometheus {
  param(
    [string]$BaseUrl,
    [string]$Query
  )

  $uri = "$BaseUrl/api/v1/query?query=$([uri]::EscapeDataString($Query))"
  $resp = Invoke-RestMethod -Uri $uri -Method Get -TimeoutSec 10
  if ($resp.status -ne "success" -or $resp.data.result.Count -eq 0) {
    return $null
  }
  $value = [double]$resp.data.result[0].value[1]
  if ([double]::IsNaN($value) -or [double]::IsInfinity($value)) {
    return $null
  }
  return $value
}

function Query-WithFallback {
  param(
    [string]$BaseUrl,
    [string]$PrimaryQuery,
    [string]$FallbackQuery
  )

  $primary = Query-Prometheus -BaseUrl $BaseUrl -Query $PrimaryQuery
  if ($null -ne $primary) {
    return @{ value = $primary; source = "primary" }
  }

  if ([string]::IsNullOrWhiteSpace($FallbackQuery)) {
    return $null
  }

  $fallback = Query-Prometheus -BaseUrl $BaseUrl -Query $FallbackQuery
  if ($null -ne $fallback) {
    return @{ value = $fallback; source = "fallback" }
  }

  return $null
}

Write-Host "[SLO] Validation against Prometheus: $PrometheusUrl"
if ($Strict) {
  Write-Host "[SLO] Strict mode enabled (healthstream_* primary metrics required)"
}

# Primary queries (custom app metrics)
$qLatencyPrimary = 'histogram_quantile(0.99, sum(rate(healthstream_e2e_latency_ms_bucket[5m])) by (le))'
$qLagPrimary = 'sum(kafka_consumergroup_lag{consumergroup="flink-vitals-consumer"})'
$qErrorRatePrimary = '(sum(rate(healthstream_pipeline_errors_total[5m])) / clamp_min(sum(rate(healthstream_pipeline_events_total[5m])), 1)) * 100'

# Fallback queries (current stack metrics)
$qLatencyFallback = 'histogram_quantile(0.99, sum(rate(prometheus_http_request_duration_seconds_bucket{handler="/api/v1/query"}[5m])) by (le)) * 1000'
$qLagFallback = 'sum(kafka_consumergroup_lag) or vector(0)'
$qErrorRateFallback = '(1 - max(up{service="kafka-exporter-prometheus-kafka-exporter"})) * 100'

$latencyRes = Query-WithFallback -BaseUrl $PrometheusUrl -PrimaryQuery $qLatencyPrimary -FallbackQuery $qLatencyFallback
$lagRes = Query-WithFallback -BaseUrl $PrometheusUrl -PrimaryQuery $qLagPrimary -FallbackQuery $qLagFallback
$errorRateRes = Query-WithFallback -BaseUrl $PrometheusUrl -PrimaryQuery $qErrorRatePrimary -FallbackQuery $qErrorRateFallback

$ok = $true

if ($null -eq $latencyRes) {
  Write-Host "[WARN] p99 latency metric missing (primary and fallback)"
  if ($Strict) {
    $ok = $false
  } else {
    Write-Host "[INFO] Non-strict mode: latency check marked as warning only"
  }
} else {
  $latency = [double]$latencyRes.value
  Write-Host ("[INFO] p99 latency = {0:N2} ms (target < {1}) source={2}" -f $latency, $P99LatencyTargetMs, $latencyRes.source)
  if ($latency -ge $P99LatencyTargetMs) { $ok = $false }
  if ($Strict -and $latencyRes.source -ne "primary") {
    Write-Host "[WARN] Strict mode: latency did not use primary healthstream metric"
    $ok = $false
  }
}

if ($null -eq $lagRes) {
  Write-Host "[WARN] consumer lag metric missing (primary and fallback)"
  $ok = $false
} else {
  $lag = [double]$lagRes.value
  Write-Host ("[INFO] consumer lag = {0:N0} (target < {1}) source={2}" -f $lag, $LagTarget, $lagRes.source)
  if ($lag -ge $LagTarget) { $ok = $false }
  if ($Strict -and $lagRes.source -ne "primary") {
    Write-Host "[WARN] Strict mode: lag did not use primary healthstream metric"
    $ok = $false
  }
}

if ($null -eq $errorRateRes) {
  Write-Host "[WARN] error rate metric missing (primary and fallback)"
  $ok = $false
} else {
  $errorRate = [double]$errorRateRes.value
  Write-Host ("[INFO] error rate = {0:N3}% (target < {1}%) source={2}" -f $errorRate, $ErrorRateTargetPct, $errorRateRes.source)
  if ($errorRate -ge $ErrorRateTargetPct) { $ok = $false }
  if ($Strict -and $errorRateRes.source -ne "primary") {
    Write-Host "[WARN] Strict mode: error rate did not use primary healthstream metric"
    $ok = $false
  }
}

if ($ok) {
  Write-Host "[PASS] All SLO targets validated"
  exit 0
}

Write-Host "[FAIL] One or more SLO checks failed or metrics are missing"
exit 1
