# RB-XXX : [Titre du Runbook]

**Catégorie** : [Incident | Maintenance | Déploiement]  
**Sévérité** : [P0-Critical | P1-High | P2-Medium | P3-Low]  
**Temps de résolution estimé** : [X minutes]  
**Dernière mise à jour** : YYYY-MM-DD

## Symptômes

Décrivez les symptômes observables de ce problème :

- Symptôme 1
- Symptôme 2
- Symptôme 3

## Impact

Décrivez l'impact sur le système et les utilisateurs :

- **Utilisateurs affectés** : [Tous | Certains | Aucun]
- **Services affectés** : [Liste des services]
- **Perte de données** : [Oui | Non]
- **Dégradation de performance** : [Oui | Non]

## Causes Possibles

Liste des causes connues ou probables :

1. **Cause 1** : Description
2. **Cause 2** : Description
3. **Cause 3** : Description

## Diagnostic

### Étape 1 : Vérifier [Composant X]

```bash
# Commande de diagnostic
kubectl get pods -n data
```

**Résultat attendu** : ...

**Si le résultat est différent** : Passer à l'étape 2

### Étape 2 : Vérifier [Composant Y]

```bash
# Commande de diagnostic
kubectl logs -n data <pod-name>
```

**Résultat attendu** : ...

**Si le résultat est différent** : Passer à l'étape 3

### Étape 3 : Vérifier [Composant Z]

```bash
# Commande de diagnostic
kubectl describe pod <pod-name> -n data
```

**Résultat attendu** : ...

## Résolution

### Solution 1 : [Nom de la solution]

**Quand l'utiliser** : Si la cause est [X]

**Étapes** :

1. Faire ceci :
   ```bash
   commande1
   ```

2. Vérifier que :
   ```bash
   commande2
   ```

3. Valider la résolution :
   ```bash
   commande3
   ```

**Temps estimé** : X minutes

### Solution 2 : [Nom de la solution]

**Quand l'utiliser** : Si la cause est [Y]

**Étapes** :

1. Faire ceci :
   ```bash
   commande1
   ```

2. Vérifier que :
   ```bash
   commande2
   ```

**Temps estimé** : X minutes

## Validation

Après avoir appliqué une solution, vérifier que :

- [ ] Le symptôme a disparu
- [ ] Les métriques sont revenues à la normale
- [ ] Aucun effet de bord n'est observé
- [ ] Les logs ne montrent plus d'erreurs

### Commandes de Validation

```bash
# Vérifier l'état des pods
kubectl get pods -n data

# Vérifier les métriques
# Aller sur Grafana : http://localhost:3000

# Vérifier les logs
kubectl logs -f -n data <pod-name>
```

## Prévention

Pour éviter que ce problème ne se reproduise :

1. **Action préventive 1** : Description
2. **Action préventive 2** : Description
3. **Action préventive 3** : Description

## Escalade

Si le problème persiste après 30 minutes :

1. **Contacter** : [Nom du responsable]
2. **Canal** : [Slack #channel / Email]
3. **Informations à fournir** :
   - Logs des 30 dernières minutes
   - Résultat des commandes de diagnostic
   - Actions déjà tentées

## Références

- [Lien vers documentation]
- [Lien vers ADR]
- [Lien vers post-mortem]

## Historique

| Date | Incident | Résolution | Durée |
|------|----------|------------|-------|
| YYYY-MM-DD | Description | Solution appliquée | X min |
