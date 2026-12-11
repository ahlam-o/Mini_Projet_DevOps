# 1. Utiliser une image Python officielle
FROM python:3.11-slim

# Empêcher la création de fichiers .pyc et forcer l'affichage immédiat des logs Python
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 2. Définir le dossier de travail
WORKDIR /app

# 3. Copier le fichier des dépendances
COPY requirements.txt .

# 4. Installer les dépendances
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copier les fichiers de l'application
COPY app.py .
COPY contacts.csv .

# 6. Exposer le port 5000
EXPOSE 5000

# 7. Lancer l'application
CMD ["python", "app.py"]
