import pandas as pd
import uuid
from project5_mission1_step2_v2 import collection

CSV_PATH = "/data/healthcare_dataset.csv"

def import_csv_to_mongo(csv_path=CSV_PATH):
    df = pd.read_csv(csv_path)
    df['record_id'] = [str(uuid.uuid4()) for _ in range(len(df))]
    records = df.to_dict(orient="records")
    for r in records:
        r["_id"] = r.pop("record_id")
    collection.insert_many(records)
    print(f"✅ Importé {len(records)} enregistrements")

if __name__ == "__main__":
    import_csv_to_mongo()
