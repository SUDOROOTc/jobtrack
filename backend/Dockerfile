# Image de développement du backend Django.
FROM python:3.12-slim

# Pas de fichiers .pyc, et logs affichés immédiatement (pas de mise en tampon).
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Dépendances d'abord : cette couche reste en cache tant que requirements.txt ne change pas.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Liste blanche : on copie uniquement ce dont l'app a besoin, jamais "COPY . ." qui
# embarquerait tout fichier présent dans le dossier (.env, CV envoyés...).
# En dev, ce code est de toute façon remplacé par le volume monté (voir docker-compose.yml).
COPY manage.py pyproject.toml ./
COPY config/ config/
COPY tracker/ tracker/

# Utilisateur sans privilèges : si l'app est compromise, l'attaquant n'est pas root.
RUN useradd --create-home --uid 1000 app
USER app

EXPOSE 8000
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
