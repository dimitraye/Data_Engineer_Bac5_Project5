# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Copier requirements et installer
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copier le script Python et le CSV
COPY project5_mission1_step2_v2.py .
COPY import_csv.py .
COPY healthcare_dataset.csv /data/healthcare_dataset.csv

# Créer dossier export
RUN mkdir -p /app/data/donnees_exportees

# CMD par défaut : lancement du script import CSV
CMD ["python", "import_csv.py"]
