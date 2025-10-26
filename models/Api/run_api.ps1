#!/usr/bin/env pwsh
# Script de démarrage de l'API FastAPI

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "   API PREDICTION ANNULATION HOTELIERE" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Vérifier si on est dans le bon dossier
if (-not (Test-Path "main.py")) {
    Write-Host "[ERREUR] Fichier main.py non trouvé!" -ForegroundColor Red
    Write-Host "Assurez-vous d'être dans le dossier models/Api/" -ForegroundColor Yellow
    exit 1
}

# Vérifier si Python est installé
try {
    $pythonVersion = python --version 2>&1
    Write-Host "[OK] Python détecté: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "[ERREUR] Python n'est pas installé ou pas dans le PATH" -ForegroundColor Red
    exit 1
}

# Vérifier si l'environnement virtuel existe
if (Test-Path "venv") {
    Write-Host "[OK] Environnement virtuel détecté" -ForegroundColor Green
    
    # Activer l'environnement virtuel
    Write-Host "[INFO] Activation de l'environnement virtuel..." -ForegroundColor Yellow
    .\venv\Scripts\Activate.ps1
} else {
    Write-Host "[AVERTISSEMENT] Pas d'environnement virtuel détecté" -ForegroundColor Yellow
    Write-Host "[INFO] Création de l'environnement virtuel..." -ForegroundColor Yellow
    
    python -m venv venv
    .\venv\Scripts\Activate.ps1
    
    Write-Host "[INFO] Installation des dépendances..." -ForegroundColor Yellow
    python -m pip install --upgrade pip
    pip install -r requirements.txt
}

# Vérifier si le modèle existe
if (Test-Path "../PKL/random_forest_model.pkl") {
    Write-Host "[OK] Modèle détecté dans ../PKL/" -ForegroundColor Green
} else {
    Write-Host "[ERREUR] Modèle non trouvé dans ../PKL/" -ForegroundColor Red
    Write-Host "Veuillez d'abord entraîner le modèle avec train_model.py" -ForegroundColor Yellow
    exit 1
}

# Démarrer l'API
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "DEMARRAGE DE L'API" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

Write-Host "URL de l'API: " -NoNewline -ForegroundColor Yellow
Write-Host "http://localhost:8000" -ForegroundColor White

Write-Host "Documentation Swagger: " -NoNewline -ForegroundColor Yellow
Write-Host "http://localhost:8000/docs" -ForegroundColor White

Write-Host "Health Check: " -NoNewline -ForegroundColor Yellow
Write-Host "http://localhost:8000/health" -ForegroundColor White

Write-Host "`nAppuyez sur Ctrl+C pour arrêter l'API`n" -ForegroundColor Gray

# Lancer l'API
python main.py

