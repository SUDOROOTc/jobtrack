# Image de développement du backend Django.
FROM python:3.12-slim

# Pas de fichiers .pyc, et logs affichés immédiatement (pas de mise en tampon).
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Dépendances d'abord : cette couche reste en cache tant que requirements.txt ne change pas.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# En dev, le code est remplacé par le volume monté (voir docker-compose.yml).
COPY . .

EXPOSE 8000
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
