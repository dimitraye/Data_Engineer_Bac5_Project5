from pymongo import MongoClient
import os
from dotenv import load_dotenv

# =========================
# Charger les variables d'environnement
# =========================
load_dotenv()

# =========================
# Configuration MongoDB
# =========================
MONGO_HOST = os.getenv("MONGO_HOST", "localhost")
MONGO_PORT = int(os.getenv("MONGO_PORT", 27017))
MONGO_DB = os.getenv("MONGO_DB", "medical_db")
MONGO_COLLECTION = os.getenv("MONGO_COLLECTION", "medical_records")

MONGO_USER = os.getenv("MONGO_ADMIN_USER", "admin")
MONGO_PASSWORD = os.getenv("MONGO_ADMIN_PASSWORD", "admin_pwd")

# =========================
# Connexion MongoDB (AVEC AUTH)
# =========================
client = MongoClient(
    f"mongodb://{MONGO_USER}:{MONGO_PASSWORD}"
    f"@{MONGO_HOST}:{MONGO_PORT}/{MONGO_DB}"
    f"?authSource=admin"
)


db = client[MONGO_DB]
collection = db[MONGO_COLLECTION]

# =========================
# Fonctions CRUD
# =========================

def insert_many(records):
    """Insère plusieurs documents dans MongoDB"""
    if not records:
        return "Aucun enregistrement à insérer"
    collection.insert_many(records)
    return f"{len(records)} enregistrements insérés"

def create_record(record):
    collection.insert_one(record)
    return "Record créé"

def read_record(record_id):
    return collection.find_one({"_id": record_id})

def update_record(record_id, update_dict):
    result = collection.update_one(
        {"_id": record_id},
        {"$set": update_dict}
    )
    return "Modifié" if result.modified_count > 0 else "Rien à modifier"

def delete_record(record_id):
    result = collection.delete_one({"_id": record_id})
    return "Supprimé" if result.deleted_count > 0 else "Non trouvé"

# =========================
# Utilitaire pour les tests
# =========================
def set_collection_for_tests(test_collection):
    """
    Permet d'injecter une collection MongoDB différente (tests pytest)
    """
    global collection
    collection = test_collection
