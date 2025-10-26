"""
Script de test pour l'API de prédiction d'annulation
"""

import requests
import json
from typing import Dict

# URL de base de l'API
BASE_URL = "http://localhost:8000"


def test_health_check():
    """Teste le health check de l'API"""
    print("\n" + "="*60)
    print("TEST HEALTH CHECK")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    print("✓ Health check OK")


def test_model_info():
    """Teste la récupération des informations du modèle"""
    print("\n" + "="*60)
    print("TEST MODEL INFO")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/model/info")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    assert response.status_code == 200
    data = response.json()
    assert "model_type" in data
    assert "num_features" in data
    print("✓ Model info OK")


def test_categories():
    """Teste la récupération des valeurs catégorielles"""
    print("\n" + "="*60)
    print("TEST VALEURS CATEGORIELLES")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/model/categories")
    print(f"Status Code: {response.status_code}")
    data = response.json()
    print(f"Response: {json.dumps(data, indent=2)}")
    
    assert response.status_code == 200
    assert "hotCode" in data
    assert "RoomTypesAgr" in data
    assert "NbEtoiles" in data
    assert "RoomCount" in data
    
    # Vérifier que les listes ne sont pas vides
    assert len(data["hotCode"]) > 0
    assert len(data["RoomTypesAgr"]) > 0
    assert len(data["NbEtoiles"]) == 5  # 1-5 étoiles
    assert len(data["RoomCount"]) == 3  # 0, 1, 2
    
    print(f"✓ Categories OK: {len(data['hotCode'])} hotels, {len(data['RoomTypesAgr'])} room types")
    return data


def test_single_prediction():
    """Teste une prédiction unique"""
    print("\n" + "="*60)
    print("TEST PREDICTION UNIQUE")
    print("="*60)
    
    # Charger l'exemple de requête
    with open("example_request.json", "r") as f:
        data = json.load(f)
    
    # Tester avec différents seuils
    for threshold in [0.3, 0.5, 0.7]:
        print(f"\n--- Seuil: {threshold} ---")
        response = requests.post(
            f"{BASE_URL}/predict",
            json=data,
            params={"threshold": threshold}
        )
        
        print(f"Status Code: {response.status_code}")
        result = response.json()
        print(f"Response: {json.dumps(result, indent=2)}")
        
        assert response.status_code == 200
        assert "prediction" in result
        assert "probability" in result
        assert "risk_level" in result
        assert 0 <= result["probability"] <= 1
        print(f"✓ Prédiction avec seuil {threshold} OK")


def test_batch_prediction():
    """Teste une prédiction batch"""
    print("\n" + "="*60)
    print("TEST PREDICTION BATCH")
    print("="*60)
    
    # Charger l'exemple de requête
    with open("example_request.json", "r") as f:
        data = json.load(f)
    
    # Créer 3 variations
    batch_data = [data.copy() for _ in range(3)]
    batch_data[1]["Duration"] = 3
    batch_data[2]["lead_time"] = 15
    
    response = requests.post(
        f"{BASE_URL}/predict/batch",
        json=batch_data,
        params={"threshold": 0.5}
    )
    
    print(f"Status Code: {response.status_code}")
    result = response.json()
    print(f"Total: {result['total']}")
    print(f"Threshold: {result['threshold']}")
    print(f"Predictions: {json.dumps(result['predictions'], indent=2)}")
    
    assert response.status_code == 200
    assert result["total"] == 3
    assert len(result["predictions"]) == 3
    print("✓ Prédiction batch OK")


def test_error_handling():
    """Teste la gestion des erreurs"""
    print("\n" + "="*60)
    print("TEST GESTION ERREURS")
    print("="*60)
    
    # Test avec données invalides
    print("\n--- Données incomplètes ---")
    incomplete_data = {"hotCode": "0DX", "Duration": 1}
    response = requests.post(f"{BASE_URL}/predict", json=incomplete_data)
    print(f"Status Code: {response.status_code}")
    assert response.status_code == 422  # Validation error
    print("✓ Validation des données OK")
    
    # Test avec seuil invalide
    print("\n--- Seuil invalide ---")
    with open("example_request.json", "r") as f:
        data = json.load(f)
    response = requests.post(
        f"{BASE_URL}/predict",
        json=data,
        params={"threshold": 1.5}
    )
    print(f"Status Code: {response.status_code}")
    assert response.status_code == 400
    print("✓ Validation du seuil OK")


def run_all_tests():
    """Exécute tous les tests"""
    print("\n" + "="*60)
    print("DÉMARRAGE DES TESTS API")
    print("="*60)
    
    try:
        test_health_check()
        test_model_info()
        test_categories()
        test_single_prediction()
        test_batch_prediction()
        test_error_handling()
        
        print("\n" + "="*60)
        print("✓ TOUS LES TESTS SONT PASSÉS!")
        print("="*60 + "\n")
        
    except AssertionError as e:
        print(f"\n✗ Test échoué: {e}")
    except requests.exceptions.ConnectionError:
        print("\n✗ Impossible de se connecter à l'API")
        print("Assurez-vous que l'API est démarrée sur http://localhost:8000")
    except Exception as e:
        print(f"\n✗ Erreur inattendue: {e}")


if __name__ == "__main__":
    run_all_tests()

