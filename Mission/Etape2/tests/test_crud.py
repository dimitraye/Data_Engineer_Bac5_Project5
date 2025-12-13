import pytest
from project5_mission1_step2_v2 import create_record, read_record, update_record, delete_record

import os
from pymongo import MongoClient

MONGO_HOST = os.getenv("MONGO_HOST", "localhost")
MONGO_PORT = int(os.getenv("MONGO_PORT", 27017))
MONGO_DB = "medical_records_test"  # Base dédiée pour les tests

@pytest.fixture(scope="module")
def mongo_collection():
    from project5_mission1_step2_v2 import collection
    client = MongoClient(MONGO_HOST, MONGO_PORT)
    db = client[MONGO_DB]
    coll = db.medical_records
    coll.delete_many({})
    # injection dans module CRUD pour tests
    collection = coll
    yield coll
    coll.drop()
    client.close()

@pytest.fixture
def sample_record():
    return {
        "_id": 1,
        "patient": {
            "first_name": "John",
            "last_name": "Doe",
            "age": 45,
            "gender": "Male",
            "blood_type": "A+"
        },
        "doctor": {
            "first_name": "Alice",
            "last_name": "Brown"
        },
        "hospital": {"name": "General Hospital"},
        "insurance": {"provider": "AXA"},
        "admission": {
            "admission_type": "Normal",
            "medical_condition": "Flu",
            "room_number": 204,
            "date_of_admission": "2024-02-01",
            "discharge_date": "2024-02-05",
            "medication": "Ibuprofen",
            "test_results": "Normal"
        },
        "billing": {"amount": 250.50}
    }

def test_create_record(mongo_collection, sample_record):
    result = create_record(sample_record)
    assert "Record créé" in result

def test_read_record(mongo_collection):
    record = read_record(1)
    assert record is not None
    assert record["patient"]["first_name"] == "John"

def test_update_record(mongo_collection):
    result = update_record(1, {"billing": {"amount": 300.0}})
    assert "Modifié" in result

def test_delete_record(mongo_collection):
    result = delete_record(1)
    assert "Supprimé" in result
