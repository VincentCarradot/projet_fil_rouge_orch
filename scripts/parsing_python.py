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

