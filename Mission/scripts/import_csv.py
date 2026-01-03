import pandas as pd
import uuid
from dotenv import load_dotenv
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.script_crud import insert_many

# =========================
# Charger variables d'environnement
# =========================
load_dotenv()
CSV_PATH = os.getenv(
    "CSV_PATH",
    r"E:\formation\Data_Engineer_Bac_5\Projet_5\ressources\healthcare_dataset.csv\healthcare_dataset.csv"
)


# =========================
# Préfixes pour nettoyage des noms
# =========================
prefixes = ['dr.', 'mr.', 'mrs.', 'ms.']

def clean_name(name):
    """
    Supprime les préfixes (Dr., Mr., Ms., etc.) et trim
    """
    if pd.isna(name):
        return name
    name_clean = name.strip()
    name_lower = name_clean.lower()
    for p in prefixes:
        if name_lower.startswith(p):
            return name_clean[len(p)+1:].strip()
    return name_clean

# =========================
# Suppression des doublons
# =========================
def delete_duplicates(df):
    before = len(df)
    df = df.drop_duplicates(
        subset=['Name', 'Date of Admission', 'Doctor'],
        keep='first'
    )
    after = len(df)
    print(f"🧹 Doublons supprimés : {before - after}")
    return df

# =========================
# Vérification et conversion des types
# =========================
def check_types(df):
    # Âge
    if 'Age' in df.columns:
        df['Age'] = pd.to_numeric(df['Age'], errors='coerce').astype('Int64')

    # Numéro de chambre
    if 'Room Number' in df.columns:
        df['Room Number'] = pd.to_numeric(df['Room Number'], errors='coerce').astype('Int64')

    # Montant facturation
    if 'Billing Amount' in df.columns:
        df['Billing Amount'] = pd.to_numeric(df['Billing Amount'], errors='coerce')

    # Dates
    for col in ['Date of Admission', 'Discharge Date']:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors='coerce')

    # Nettoyage des chaînes
    string_columns = [
        'Gender',
        'Blood Type',
        'Medical Condition',
        'Admission Type',
        'Medication',
        'Test Results',
        'Hospital',
        'Insurance Provider'
    ]
    for col in string_columns:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    print("Types conformes au schéma MongoDB")
    return df

# =========================
# Pipeline CSV → Mongo
# =========================
def import_csv_to_mongo(csv_path=CSV_PATH):
    # 1️⃣ Lecture CSV
    df = pd.read_csv(csv_path)
    print(f"CSV chargé : {df.shape}")

    # 2️⃣ Typage et doublons
    df = check_types(df)
    df = delete_duplicates(df)

    # 3️⃣ Nettoyage des noms
    df['Name'] = df['Name'].apply(clean_name)
    df[['first_name', 'last_name']] = df['Name'].str.split(' ', n=1, expand=True)

    df['Doctor'] = df['Doctor'].apply(clean_name)
    df[['doctor_first_name', 'doctor_last_name']] = df['Doctor'].str.split(' ', n=1, expand=True)

    # 4️⃣ Renommage colonnes pour MongoDB
    df.rename(columns={
        'Medical Condition': 'medical_condition',
        'Admission Type': 'admission_type',
        'Room Number': 'room_number',
        'Date of Admission': 'date_of_admission',
        'Discharge Date': 'discharge_date',
        'Medication': 'medication',
        'Test Results': 'test_result'
    }, inplace=True)

    # 5️⃣ Création _id
    df['record_id'] = [str(uuid.uuid4()) for _ in range(len(df))]
    records = df.to_dict(orient="records")
    for r in records:
        r["_id"] = r.pop("record_id")

    # 6️⃣ Insertion dans MongoDB via CRUD
    result = insert_many(records)
    print(f"Import terminé : {result}")

# =========================
# Point d'entrée
# =========================
if __name__ == "__main__":
    import_csv_to_mongo()
    

print("DB :", os.getenv("MONGO_DB"))
print("CSV :", os.getenv("CSV_PATH"))
