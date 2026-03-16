# RB-003 : Incident sécurité (secret exposé)

**Catégorie** : Incident  
**Sévérité** : P0-Critical  
**Temps de résolution estimé** : 45 minutes  
**Dernière mise à jour** : 2026-02-26

## Symptômes

- Secret trouvé en clair dans un fichier ou dans l'historique git.
- Alerte de scan sécurité ou revue manuelle.

## Impact

- **Utilisateurs affectés** : Potentiellement tous
- **Services affectés** : Tous les services utilisant ce secret
- **Perte de données** : Potentielle
- **Dégradation de performance** : Variable

## Diagnostic

```bash
git log --all -p | grep -iE "password|token|apikey|secret"
kubectl get secrets -A
kubectl auth can-i --list -n data
```

## Résolution

1. Révoquer immédiatement le secret compromis.
2. Régénérer une nouvelle valeur et la pousser via Kubernetes Secret.
3. Purger le secret de l'historique git si nécessaire.
4. Redéployer les workloads dépendants.

## Validation

- Ancien secret invalide.
- Nouveau secret actif et fonctionnel.
- Scan sécurité sans nouvelle fuite.

## Prévention

- Utiliser uniquement Kubernetes Secrets.
- Bloquer les patterns sensibles avant commit.
- Exécuter régulièrement `scripts/security_audit.ps1`.
