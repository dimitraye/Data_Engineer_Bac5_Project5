import pandas as pd
from pymongo import MongoClient
import os
import uuid

# 1️⃣ Connexion à MongoDB
mongo_host = os.getenv("MONGO_HOST", "host.docker.internal")
mongo_port = int(os.getenv("MONGO_PORT", 27017))
mongo_db_name = os.getenv("MONGO_DB", "medical_records")

client = MongoClient(host=mongo_host, port=mongo_port)
db = client[mongo_db_name]

# 2️⃣ Lecture du CSV
csv_path = "/data/healthcare_dataset.csv"  # chemin dans le conteneur
df = pd.read_csv(csv_path)
print("✅ CSV chargé :", df.shape)
print(df.head(3))

# 3️⃣ Nettoyage des noms
prefixes = ['dr.', 'mr.', 'mrs.', 'ms.']

def clean_name(name):
    if pd.isna(name):
        return name
    name_clean = name.strip()
    name_lower = name_clean.lower()
    for p in prefixes:
        if name_lower.startswith(p):
            return name_clean[len(p)+1:]
    return name_clean

df['Name'] = df['Name'].apply(clean_name)
df[['first_name', 'last_name']] = df['Name'].str.split(' ', n=1, expand=True)

df['Doctor'] = df['Doctor'].apply(clean_name)
df[['doctor_first_name', 'doctor_last_name']] = df['Doctor'].str.split(' ', n=1, expand=True)

# 4️⃣ Renommer les colonnes pour MongoDB
df.rename(columns={
    'Medical Condition': 'medical_condition',
    'Admission Type': 'admission_type',
    'Room Number': 'room_number',
    'Date of Admission': 'date_of_admission',
    'Discharge Date': 'discharge_date',
    'Medication': 'medication',
    'Test Results': 'test_result'
}, inplace=True)

# 5️⃣ Créer un _id unique pour MongoDB
df['record_id'] = [str(uuid.uuid4()) for _ in range(len(df))]
records = df.to_dict(orient="records")
for r in records:
    r["_id"] = r.pop("record_id")

# 6️⃣ Insertion dans MongoDB
db.medical_records.insert_many(records)
print(f"✅ Importé {len(records)} enregistrements dans la collection 'medical_records'")
