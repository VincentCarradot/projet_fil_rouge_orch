# Release v1.0 Checklist

Date cible: 2026-02-26

## 1. Stabilisation

- [ ] Job Flink compilé (`mvn -DskipTests compile`)
- [ ] Paramètres de parallélisme validés en charge
- [ ] Batch ClickHouse validé (500-1000)

## 2. Sécurité / RGPD

- [ ] Audit sécurité exécuté (`scripts/security_audit.ps1`)
- [ ] Vérification RBAC et service accounts
- [ ] Vérification data minimization (pas de PII superflue)

## 3. SLOs

- [ ] p99 latence E2E < 500ms
- [ ] lag consumer < 1000
- [ ] taux d'erreur < 1%

## 4. Démo

- [ ] Dashboard Kafka Health OK
- [ ] Dashboard ICU Monitor OK
- [ ] Scénario d'alerte SPO2 < 90 testé

## 5. Freeze

- [ ] Tag git `v1.0` créé
- [ ] Environnement local figé (versions notées)
- [ ] Plan rollback disponible
