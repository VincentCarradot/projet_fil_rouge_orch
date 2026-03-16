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