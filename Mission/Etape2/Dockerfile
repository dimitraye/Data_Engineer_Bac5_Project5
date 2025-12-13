FROM python:3.11-slim

# Répertoire de travail dans le conteneur
WORKDIR /app

# Copier requirements.txt et installer les packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copier le script Python
COPY project5_mission1_step2.py .

# Copier le CSV (maintenant dans Etape2)
COPY healthcare_dataset.csv /data/healthcare_dataset.csv

# Créer le dossier pour exporter les fichiers
RUN mkdir -p /app/data/donnees_exportees

# Exécuter le script automatiquement
CMD ["python", "project5_mission1_step2.py"]
