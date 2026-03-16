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