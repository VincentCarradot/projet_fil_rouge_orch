# 📊 Instructions de Téléchargement du Dataset MIMIC-IV

## Vue d'ensemble

Le projet utilise le dataset **MIMIC-IV Demo** (Medical Information Mart for Intensive Care), un ensemble de données cliniques réelles **dé-identifiées** provenant du Beth Israel Deaconess Medical Center.

⚠️ **Important** : Ce dataset est conforme aux normes HIPAA et ne contient aucune information permettant d'identifier les patients.

---

## Option 1 : Téléchargement depuis PhysioNet (Recommandé)

### Étape 1 : Créer un Compte PhysioNet

1. Aller sur [PhysioNet](https://physionet.org/)
2. Cliquer sur "Register" et créer un compte
3. Compléter le profil (requis pour accéder aux datasets)

### Étape 2 : Compléter la Formation CITI

PhysioNet requiert une formation sur l'éthique de la recherche :

1. Aller sur [CITI Program](https://www.citiprogram.org/)
2. S'inscrire et compléter le cours "Data or Specimens Only Research"
3. Télécharger le certificat (PDF)
4. Uploader le certificat sur votre profil PhysioNet

⏱️ **Durée** : ~2-3 heures (peut être fait avant le début du projet)

### Étape 3 : Télécharger MIMIC-IV Demo

1. Aller sur [MIMIC-IV Demo v2.2](https://physionet.org/content/mimic-iv-demo/2.2/)
2. Cliquer sur "Files" puis "Download the ZIP file"
3. Extraire l'archive dans le dossier `data/mimic-iv-demo/`

```bash
# Créer le dossier de données
mkdir -p data/mimic-iv-demo

# Extraire l'archive
unzip mimic-iv-demo-2.2.zip -d data/mimic-iv-demo/
```

### Structure du Dataset

```
data/mimic-iv-demo/
├── icu/
│   ├── chartevents.csv          # ⭐ Signes vitaux (utilisé dans le projet)
│   ├── d_items.csv              # Dictionnaire des items
│   ├── icustays.csv             # Séjours en ICU
│   └── ...
├── hosp/
│   ├── labevents.csv            # ⭐ Résultats biologiques (utilisé dans le projet)
│   ├── admissions.csv           # Admissions hospitalières
│   ├── patients.csv             # Informations patients
│   └── ...
└── README.txt
```

---

## Option 2 : Téléchargement depuis Kaggle (Alternative Rapide)

### Étape 1 : Installer Kaggle CLI

```bash
pip install kaggle
```

### Étape 2 : Configurer l'API Kaggle

1. Aller sur [Kaggle Account Settings](https://www.kaggle.com/settings)
2. Cliquer sur "Create New API Token"
3. Placer le fichier `kaggle.json` dans `~/.kaggle/`

```bash
mkdir -p ~/.kaggle
mv ~/Downloads/kaggle.json ~/.kaggle/
chmod 600 ~/.kaggle/kaggle.json
```

### Étape 3 : Télécharger le Dataset

```bash
# Télécharger depuis Kaggle
kaggle datasets download -d maalona/mimic-iv-clinical-database

# Extraire
unzip mimic-iv-clinical-database.zip -d data/mimic-iv-demo/
```

---

## Option 3 : Dataset Synthétique (Backup)

Si vous ne pouvez pas accéder à MIMIC-IV, un script de génération de données synthétiques est fourni :

```bash
# Générer des données synthétiques (100 patients)
python scripts/generate_synthetic_data.py --patients 100 --output data/mimic-iv-demo/
```

⚠️ **Attention** : Les données synthétiques ne sont pas réalistes et ne doivent être utilisées qu'en dernier recours.

---

## Fichiers Clés pour le Projet

### 1. `icu/chartevents.csv`

Contient les signes vitaux horodatés des patients en réanimation.

**Colonnes importantes** :

| Colonne | Type | Description | Exemple |
|---------|------|-------------|---------|
| `subject_id` | INT | Identifiant unique du patient | 10012853 |
| `hadm_id` | INT | Identifiant de l'admission | 29079034 |
| `stay_id` | INT | Identifiant du séjour ICU | 39553978 |
| `charttime` | TIMESTAMP | Heure de la mesure | 2178-05-14 19:00:00 |
| `itemid` | INT | Code du signe vital | 220045 |
| `value` | VARCHAR | Valeur (texte) | "85" |
| `valuenum` | FLOAT | Valeur numérique | 85.0 |
| `valueuom` | VARCHAR | Unité de mesure | "bpm" |

**Codes ITEMID principaux** :

| ITEMID | Métrique | Unité | Plage Normale |
|--------|----------|-------|---------------|
| 220045 | Fréquence Cardiaque (HR) | bpm | 60-100 |
| 220277 | Saturation O2 (SPO2) | % | 95-100 |
| 220050 | Pression Artérielle Systolique | mmHg | 90-120 |
| 220051 | Pression Artérielle Moyenne | mmHg | 70-100 |
| 223761 | Température | °C | 36.5-37.5 |
| 220210 | Fréquence Respiratoire | /min | 12-20 |

### 2. `hosp/labevents.csv`

Résultats d'analyses biologiques.

**Colonnes importantes** :

| Colonne | Type | Description | Exemple |
|---------|------|-------------|---------|
| `subject_id` | INT | Identifiant unique du patient | 10012853 |
| `hadm_id` | INT | Identifiant de l'admission | 29079034 |
| `charttime` | TIMESTAMP | Heure du prélèvement | 2178-05-14 19:00:00 |
| `itemid` | INT | Code du test biologique | 50912 |
| `valuenum` | FLOAT | Valeur numérique | 1.2 |
| `valueuom` | VARCHAR | Unité de mesure | "mg/dL" |
| `flag` | VARCHAR | Indicateur (normal/abnormal) | "abnormal" |

**Codes ITEMID principaux** :

| ITEMID | Test | Unité | Plage Normale |
|--------|------|-------|---------------|
| 50912 | Créatinine | mg/dL | 0.7-1.3 |
| 50971 | Potassium | mEq/L | 3.5-5.0 |
| 50983 | Sodium | mEq/L | 136-145 |
| 51006 | Urée | mg/dL | 7-20 |
| 50902 | Lactate | mmol/L | 0.5-2.2 |

---

## Préparation des Données

### Script de Nettoyage

Un script Python est fourni pour nettoyer et préparer les données :

```bash
# Nettoyer et filtrer les données
python scripts/prepare_data.py \
  --input data/mimic-iv-demo/icu/chartevents.csv \
  --output data/processed/vitals_clean.csv \
  --items 220045,220277,220050
```

### Filtres Appliqués

1. **Filtrage par ITEMID** : Conserver uniquement HR, SPO2, ABP
2. **Suppression des valeurs nulles** : Retirer les lignes avec `valuenum` NULL
3. **Filtrage des valeurs aberrantes** :
   - HR : 20-200 bpm
   - SPO2 : 50-100 %
   - ABP : 40-200 mmHg
4. **Tri chronologique** : Ordonner par `charttime`

### Statistiques du Dataset

Après nettoyage, vous devriez avoir :

- **~50 000 événements** de signes vitaux
- **~100 patients** uniques
- **~3 types de métriques** (HR, SPO2, ABP)
- **Période couverte** : ~1 mois de données

---

## Vérification de l'Installation

### Test 1 : Vérifier la Structure

```bash
# Lister les fichiers
ls -lh data/mimic-iv-demo/icu/chartevents.csv
ls -lh data/mimic-iv-demo/hosp/labevents.csv
```

**Taille attendue** :
- `chartevents.csv` : ~50-100 MB
- `labevents.csv` : ~10-20 MB

### Test 2 : Compter les Lignes

```bash
# Compter les événements
wc -l data/mimic-iv-demo/icu/chartevents.csv
# Attendu : ~250 000 lignes

wc -l data/mimic-iv-demo/hosp/labevents.csv
# Attendu : ~50 000 lignes
```

### Test 3 : Vérifier les Colonnes

```bash
# Afficher les premières lignes
head -n 5 data/mimic-iv-demo/icu/chartevents.csv
```

**Sortie attendue** :

```
subject_id,hadm_id,stay_id,charttime,storetime,itemid,value,valuenum,valueuom,warning
10012853,29079034,39553978,2178-05-14 19:00:00,2178-05-14 19:12:31,220045,85,85.0,bpm,0
10012853,29079034,39553978,2178-05-14 19:00:00,2178-05-14 19:12:31,220277,98,98.0,%,0
...
```

### Test 4 : Tester le Parsing Python

```python
import pandas as pd

# Charger le fichier
df = pd.read_csv('data/mimic-iv-demo/icu/chartevents.csv')

# Afficher les infos
print(f"Nombre de lignes : {len(df)}")
print(f"Colonnes : {df.columns.tolist()}")
print(f"Patients uniques : {df['subject_id'].nunique()}")

# Filtrer les signes vitaux
vitals = df[df['itemid'].isin([220045, 220277, 220050])]
print(f"Événements de signes vitaux : {len(vitals)}")
```

**Sortie attendue** :

```
Nombre de lignes : 250000
Colonnes : ['subject_id', 'hadm_id', 'stay_id', 'charttime', ...]
Patients uniques : 100
Événements de signes vitaux : 50000
```

---

## Conformité RGPD & Éthique

### Données Dé-identifiées

Le dataset MIMIC-IV Demo est **totalement anonymisé** selon la méthode "Safe Harbor" de HIPAA :

1. ✅ **Identifiants supprimés** : Noms, adresses, numéros de téléphone
2. ✅ **Dates décalées** : Toutes les dates sont décalées de façon aléatoire
3. ✅ **Âges > 89 ans masqués** : Remplacés par "> 89"
4. ✅ **Codes postaux tronqués** : Seuls les 3 premiers chiffres conservés

### Utilisation Autorisée

✅ **Autorisé** :
- Utilisation pédagogique (formation, projets étudiants)
- Recherche académique
- Développement d'algorithmes de ML
- Benchmarking de systèmes

❌ **Interdit** :
- Tentative de ré-identification des patients
- Utilisation commerciale sans licence
- Partage public du dataset complet (hors PhysioNet)

### Citation Requise

Si vous publiez des résultats basés sur MIMIC-IV, citez :

```
Johnson, A., Bulgarelli, L., Pollard, T., Horng, S., Celi, L. A., & Mark, R. (2023). 
MIMIC-IV (version 2.2). PhysioNet. https://doi.org/10.13026/6mm1-ek67
```

---

## Troubleshooting

### Problème 1 : Accès Refusé sur PhysioNet

**Symptôme** : "You must complete credentialing to access this file"

**Solution** :
1. Vérifier que le certificat CITI est uploadé
2. Attendre 24-48h pour validation du compte
3. Utiliser l'Option 2 (Kaggle) en attendant

### Problème 2 : Fichier CSV Corrompu

**Symptôme** : Erreurs de parsing avec Pandas

**Solution** :
```bash
# Re-télécharger le fichier
rm data/mimic-iv-demo/icu/chartevents.csv
# Puis re-télécharger depuis PhysioNet ou Kaggle
```

### Problème 3 : Mémoire Insuffisante

**Symptôme** : "MemoryError" lors du chargement

**Solution** :
```python
# Charger par chunks
chunks = pd.read_csv('chartevents.csv', chunksize=10000)
for chunk in chunks:
    # Traiter chaque chunk
    process(chunk)
```

### Problème 4 : Colonnes Manquantes

**Symptôme** : KeyError sur 'valuenum' ou 'itemid'

**Solution** :
```python
# Vérifier les colonnes disponibles
df = pd.read_csv('chartevents.csv', nrows=5)
print(df.columns.tolist())

# Adapter le code selon les colonnes présentes
```

---

## Scripts Utiles

### Script 1 : Téléchargement Automatique

```bash
#!/bin/bash
# download_dataset.sh

set -e

echo "Téléchargement du dataset MIMIC-IV Demo..."

# Créer le dossier
mkdir -p data/mimic-iv-demo

# Télécharger depuis Kaggle
if command -v kaggle &> /dev/null; then
    echo "Utilisation de Kaggle CLI..."
    kaggle datasets download -d maalona/mimic-iv-clinical-database
    unzip -o mimic-iv-clinical-database.zip -d data/mimic-iv-demo/
    rm mimic-iv-clinical-database.zip
else
    echo "❌ Kaggle CLI non installé. Installez-le avec : pip install kaggle"
    echo "Ou téléchargez manuellement depuis PhysioNet."
    exit 1
fi

echo "✅ Dataset téléchargé avec succès !"
```

### Script 2 : Validation du Dataset

```python
# validate_dataset.py

import pandas as pd
import sys

def validate_dataset(path):
    """Valide la structure et le contenu du dataset."""
    
    print(f"Validation de {path}...")
    
    try:
        # Charger le fichier
        df = pd.read_csv(path, nrows=1000)
        
        # Vérifier les colonnes requises
        required_cols = ['subject_id', 'charttime', 'itemid', 'valuenum']
        missing_cols = [col for col in required_cols if col not in df.columns]
        
        if missing_cols:
            print(f"❌ Colonnes manquantes : {missing_cols}")
            return False
        
        # Vérifier les types
        if not pd.api.types.is_numeric_dtype(df['valuenum']):
            print("❌ La colonne 'valuenum' doit être numérique")
            return False
        
        # Vérifier les valeurs nulles
        null_pct = df['valuenum'].isnull().sum() / len(df) * 100
        print(f"✅ Valeurs nulles : {null_pct:.2f}%")
        
        # Vérifier les patients uniques
        n_patients = df['subject_id'].nunique()
        print(f"✅ Patients uniques : {n_patients}")
        
        print("✅ Dataset valide !")
        return True
        
    except Exception as e:
        print(f"❌ Erreur : {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python validate_dataset.py <path_to_csv>")
        sys.exit(1)
    
    path = sys.argv[1]
    is_valid = validate_dataset(path)
    sys.exit(0 if is_valid else 1)
```

---

## Ressources Supplémentaires

### Documentation MIMIC-IV

- [MIMIC-IV Documentation Officielle](https://mimic.mit.edu/docs/iv/)
- [MIMIC Code Repository](https://github.com/MIT-LCP/mimic-code)
- [MIMIC-IV Tables Schema](https://mit-lcp.github.io/mimic-schema-spy/relationships.html)

### Tutoriels

- [Getting Started with MIMIC-IV](https://mimic.mit.edu/docs/iv/tutorials/intro/)
- [Querying MIMIC-IV with SQL](https://mimic.mit.edu/docs/iv/tutorials/sql/)
- [MIMIC-IV Concepts](https://github.com/MIT-LCP/mimic-code/tree/main/mimic-iv/concepts)

### Papiers de Recherche

- [MIMIC-IV: A freely accessible electronic health record dataset](https://www.nature.com/articles/s41597-022-01899-x)

---

## Contact & Support

Si vous rencontrez des problèmes avec le téléchargement du dataset :

1. **Forum PhysioNet** : [https://groups.google.com/g/mimic-users](https://groups.google.com/g/mimic-users)
2. **GitHub Issues** : [https://github.com/MIT-LCP/mimic-code/issues](https://github.com/MIT-LCP/mimic-code/issues)
3. **Formateur** : [votre.email@ynov.com]

---

**✅ Une fois le dataset téléchargé, vous êtes prêt à démarrer le projet !**
