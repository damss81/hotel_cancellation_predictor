# ============================================
# Dockerfile pour l'API de Prédiction d'Annulations
# ============================================

FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Utilisateur non-root
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Dépendances système (pour compatibilité sklearn/pandas)
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Créer l'arborescence
WORKDIR /app/Api

# Installer les dépendances Python
COPY Api/requirements.txt /app/Api/requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r /app/Api/requirements.txt

# Copier le code de l'API (garde les imports 'from Api...')
COPY Api/ /app/Api/

# Préparer l'emplacement attendu par PredictionService: /app/data/models
RUN mkdir -p /app/data/models

# Copier uniquement les fichiers modèles utilisés par l'API
# (PredictionService charge: model_annulation_hotel.joblib, scaler.joblib,
#  one_hot_encoders.joblib, label_encoders.joblib, feature_columns.joblib)
COPY Api/models/model_annulation_hotel.joblib /app/data/models/
COPY Api/models/scaler.joblib /app/data/models/
COPY Api/models/one_hot_encoders.joblib /app/data/models/
COPY Api/models/label_encoders.joblib /app/data/models/
COPY Api/models/feature_columns.joblib /app/data/models/

# Permissions
RUN chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

# Labels et métadonnées
LABEL version="1.0"
LABEL description="API de Prédiction d'Annulations de Réservations Hôtelières"
LABEL maintainer="E-Axess Team"

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]