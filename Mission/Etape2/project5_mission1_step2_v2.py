from pymongo import MongoClient
import os

MONGO_HOST = os.getenv("MONGO_HOST", "localhost")
MONGO_PORT = int(os.getenv("MONGO_PORT", 27017))
MONGO_DB = os.getenv("MONGO_DB", "medical_records")

client = MongoClient(host=MONGO_HOST, port=MONGO_PORT)
db = client[MONGO_DB]
collection = db.medical_records

def create_record(record):
    collection.insert_one(record)
    return "Record créé"

def read_record(record_id):
    return collection.find_one({"_id": record_id})

def update_record(record_id, update_dict):
    result = collection.update_one({"_id": record_id}, {"$set": update_dict})
    if result.modified_count > 0:
        return "Modifié"
    return "Rien à modifier"

def delete_record(record_id):
    result = collection.delete_one({"_id": record_id})
    if result.deleted_count > 0:
        return "Supprimé"
    return "Non trouvé"
