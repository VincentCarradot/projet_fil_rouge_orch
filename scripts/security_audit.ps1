param(
  [string]$Namespaces = "data,monitoring,ai-ml"
)

$ErrorActionPreference = "Continue"
$nsList = $Namespaces.Split(",") | ForEach-Object { $_.Trim() } | Where-Object { $_ -ne "" }

Write-Host "[AUDIT] Security audit started"

if (-not (Get-Command kubectl -ErrorAction SilentlyContinue)) {
  Write-Host "[WARN] kubectl not found. Install kubectl and retry."
  exit 1
}

Write-Host "`n[1/4] Searching potential secrets in tracked files"
$patterns = @("password", "passwd", "secret", "token", "apikey", "api_key")
$hits = git grep -n -I -E ($patterns -join "|") 2>$null
if ($LASTEXITCODE -eq 0 -and $hits) {
  Write-Host "[WARN] Potential secret patterns found:"
  $hits | Select-Object -First 30 | ForEach-Object { Write-Host "  $_" }
} else {
  Write-Host "[OK] No obvious secret pattern found in tracked files"
}

Write-Host "`n[2/4] RBAC quick check"
$canList = kubectl auth can-i --list 2>$null
if ($LASTEXITCODE -eq 0) {
  Write-Host "[OK] RBAC query available"
  $canList | Select-Object -First 10 | ForEach-Object { Write-Host "  $_" }
} else {
  Write-Host "[WARN] Cannot query RBAC (check kube context/auth)"
}

Write-Host "`n[3/4] ServiceAccounts and secret references"
foreach ($ns in $nsList) {
  Write-Host "Namespace: $ns"
  kubectl get sa -n $ns 2>$null
}

Write-Host "`n[4/4] Security context scan (runAsNonRoot)"
foreach ($ns in $nsList) {
  $pods = kubectl get pods -n $ns -o json 2>$null | ConvertFrom-Json
  if (-not $pods) {
    Write-Host "  [WARN] No pod data for namespace $ns"
    continue
  }

  foreach ($pod in $pods.items) {
    $podName = $pod.metadata.name
    foreach ($container in $pod.spec.containers) {
      $runAsNonRoot = $container.securityContext.runAsNonRoot
      if ($runAsNonRoot -ne $true) {
        Write-Host "  [WARN] $ns/$podName container=$($container.name) runAsNonRoot is not true"
      }
    }
  }
}

Write-Host "`n[AUDIT] Finished"
