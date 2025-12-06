#!/usr/bin/env python
# coding: utf-8

# In[1]:


get_ipython().system('pip install pandas pymongo')


# In[2]:


import pandas as pd
from pymongo import MongoClient
import os
import uuid


# CONNEXION A MONGODB

# In[3]:


# Connexion à MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["medical_db"]


# ACCES AU FICHIER CSV ORIGINAL
# 

# In[4]:


# Chemin vers mon CSV
csv_path = r"E:\formation\Data_Engineer_Bac_5\Projet_5\ressources\healthcare_dataset.csv\healthcare_dataset.csv"

# Lire le CSV
df = pd.read_csv(csv_path)

# Afficher les 5 premières lignes pour vérifier
df.head()


# CREATION DU DOSSIER EXPORT

# In[5]:


export_path = r"E:\formation\Data_Engineer_Bac_5\Projet_5\Mission\Etape1\donnees_exportees"
os.makedirs(export_path, exist_ok=True)


# SUPPRESSION DES PREFIXES

# In[6]:


# Liste des préfixes à supprimer
prefixes = ['dr.', 'mr.', 'mrs.', 'ms.']

def clean_name(name):
    if pd.isna(name):
        return name
    name_clean = name.strip()  # enlever espaces début/fin
    name_lower = name_clean.lower()
    for p in prefixes:
        if name_lower.startswith(p):
            # Supprime le préfixe + l'espace
            return name_clean[len(p)+1:]
    return name_clean

# Nettoyer Patient
df['Name'] = df['Name'].apply(clean_name)
df[['first_name', 'last_name']] = df['Name'].str.split(' ', n=1, expand=True)

# Nettoyer Doctor
df['Doctor'] = df['Doctor'].apply(clean_name)
df[['doctor_first_name', 'doctor_last_name']] = df['Doctor'].str.split(' ', n=1, expand=True)


# CREATION ET EXTRACTION DE LA TABLE PATIENT

# In[7]:


# Séparer first_name / last_name
df[['first_name', 'last_name']] = df['Name'].str.split(' ', n=1, expand=True)

# Patients uniques
df_patients = df[['first_name', 'last_name', 'Age', 'Gender', 'Blood Type']].drop_duplicates()

# Patient IDs
df_patients['patient_id'] = [str(uuid.uuid4()) for _ in range(len(df_patients))]

# Export CSV
df_patients.to_csv(os.path.join(export_path, 'patients.csv'), index=False)


# UTILISER patient_id COMME _id

# In[8]:


# -----------------------------
# 1️⃣ Patients
# -----------------------------
df_patients = pd.read_csv(f"{export_path}/patients.csv")
patients_records = df_patients.to_dict(orient="records")

# Utiliser patient_id comme _id
for r in patients_records:
    r["_id"] = r.pop("patient_id")

db.patients.insert_many(patients_records)
print(f"Importé {len(patients_records)} patients")


# CREATION ET EXTRACTION DE LA TABLE DOCTOR

# In[9]:


# Docteurs uniques à partir des colonnes doctor_first_name / doctor_last_name
df_doctors = df[['doctor_first_name', 'doctor_last_name']].drop_duplicates()

# Ajouter doctor_id
df_doctors['doctor_id'] = [str(uuid.uuid4()) for _ in range(len(df_doctors))]

# Export CSV
df_doctors.to_csv(os.path.join(export_path, 'doctors.csv'), index=False)


# UTILISER doctor_id COMME _id

# In[10]:


# -----------------------------
# 2️⃣ Doctors
# -----------------------------
df_doctors = pd.read_csv(f"{export_path}/doctors.csv")
doctors_records = df_doctors.to_dict(orient="records")

for r in doctors_records:
    r["_id"] = r.pop("doctor_id")

db.doctors.insert_many(doctors_records)
print(f"Importé {len(doctors_records)} docteurs")


# CREATION ET EXTRACTION DE LA TABLE HOPITAL

# In[11]:


# Hôpitaux uniques
df_hospitals = df[['Hospital']].drop_duplicates()

# Hospital IDs
df_hospitals['hospital_id'] = [str(uuid.uuid4()) for _ in range(len(df_hospitals))]

# Export CSV
df_hospitals.to_csv(os.path.join(export_path, 'hospitals.csv'), index=False)


# UTILISER hospital_id COMME _id

# In[12]:


# -----------------------------
# 3️⃣ Hospitals
# -----------------------------
df_hospitals = pd.read_csv(f"{export_path}/hospitals.csv")
hospitals_records = df_hospitals.to_dict(orient="records")

for r in hospitals_records:
    r["_id"] = r.pop("hospital_id")

db.hospitals.insert_many(hospitals_records)
print(f"Importé {len(hospitals_records)} hôpitaux")


# CREATION ET EXTRACTION DE LA TABLE INSURANCE_PROVIDER

# In[13]:


# Assurances uniques
df_insurance_providers = df[['Insurance Provider']].drop_duplicates()

# Export CSV
df_insurance_providers.to_csv(os.path.join(export_path, 'insurance_providers.csv'), index=False)


# UTILISER insurance_id COMME _id

# In[14]:


# -----------------------------
# 4️⃣ Insurance Providers
# -----------------------------
df_insurance = pd.read_csv(f"{export_path}/insurance_providers.csv")

# Vérifie si insurance_id existe sinon le créer
if "insurance_id" not in df_insurance.columns:
    import uuid
    df_insurance['insurance_id'] = [str(uuid.uuid4()) for _ in range(len(df_insurance))]
    df_insurance.to_csv(f"{export_path}/insurance_providers.csv", index=False)

insurance_records = df_insurance.to_dict(orient="records")

for r in insurance_records:
    r["_id"] = r.pop("insurance_id")

db.insurance_providers.insert_many(insurance_records)
print(f"Importé {len(insurance_records)} assurances")


# CREATION ET EXTRACTION DE LA TABLE ADMISSION

# In[15]:


# Patients
patient_map = dict(zip(df_patients['first_name'] + ' ' + df_patients['last_name'], df_patients['patient_id']))
df['patient_id'] = df['Name'].map(patient_map)

# Mapping doctor_name -> doctor_id
doctor_map = dict(zip(
    df_doctors['doctor_first_name'] + ' ' + df_doctors['doctor_last_name'],
    df_doctors['doctor_id']
))

# Ajouter doctor_id dans df
df['doctor_id'] = (df['doctor_first_name'] + ' ' + df['doctor_last_name']).map(doctor_map)



# Hospitals
hospital_map = dict(zip(df_hospitals['Hospital'], df_hospitals['hospital_id']))
df['hospital_id'] = df['Hospital'].map(hospital_map)


# In[16]:


df.rename(columns={
    'Medical Condition': 'medical_condition',
    'Admission Type': 'admission_type',
    'Room Number': 'room_number',
    'Date of Admission': 'date_of_admission',
    'Discharge Date': 'discharge_date',
    'Medication': 'medication',
    'Test Results': 'test_result'   # note le s à la fin
}, inplace=True)


# In[17]:


# Créer admission_id unique
df['admission_id'] = [str(uuid.uuid4()) for _ in range(len(df))]

# Sélectionner les colonnes
df_admissions = df[[
    'admission_id', 'patient_id', 'doctor_id', 'hospital_id',
    'medical_condition', 'admission_type', 'room_number',
    'date_of_admission', 'discharge_date', 'medication', 'test_result'
]].drop_duplicates()

# Export CSV
df_admissions.to_csv(os.path.join(export_path, 'admissions.csv'), index=False)


# UTILISER admission_id COMME _id

# In[18]:


# -----------------------------
# 5️⃣ Admissions
# -----------------------------
df_admissions = pd.read_csv(f"{export_path}/admissions.csv")
admissions_records = df_admissions.to_dict(orient="records")

for r in admissions_records:
    r["_id"] = r.pop("admission_id")

db.admissions.insert_many(admissions_records)
print(f"Importé {len(admissions_records)} admissions")


# CREATION ET EXTRACTION DE LA TABLE BILLING

# In[19]:


df['billing_id'] = [str(uuid.uuid4()) for _ in range(len(df))]

# Mapping insurance_provider -> insurance_id
insurance_map = dict(zip(
    df_insurance_providers['Insurance Provider'], 
    df_insurance_providers['insurance_id'] if 'insurance_id' in df_insurance_providers else [str(uuid.uuid4()) for _ in range(len(df_insurance_providers))]
))

# Si tu n'as pas encore créé les IDs dans df_insurance_providers :
if 'insurance_id' not in df_insurance_providers.columns:
    df_insurance_providers['insurance_id'] = [str(uuid.uuid4()) for _ in range(len(df_insurance_providers))]
    df_insurance_providers.to_csv(os.path.join(export_path, 'insurance_providers.csv'), index=False)
    # mettre à jour le mapping
    insurance_map = dict(zip(df_insurance_providers['Insurance Provider'], df_insurance_providers['insurance_id']))

# Ajouter insurance_id dans df
df['insurance_id'] = df['Insurance Provider'].map(insurance_map)

df_billing = df[[
    'billing_id',
    'admission_id',
    'insurance_id',
    'Billing Amount'   # ou 'billing_amount' si tu as renommé les colonnes en snake_case
]].rename(columns={'Billing Amount': 'amount'})

# Export CSV
df_billing.to_csv(os.path.join(export_path, 'billings.csv'), index=False)


# UTILISER billing_id COMME _id

# In[20]:


# -----------------------------
# 6️⃣ Billings
# -----------------------------
df_billing = pd.read_csv(f"{export_path}/billings.csv")
billing_records = df_billing.to_dict(orient="records")

for r in billing_records:
    r["_id"] = r.pop("billing_id")

db.billings.insert_many(billing_records)
print(f"Importé {len(billing_records)} factures")

