"""
Exemple d'utilisation de l'API avec récupération des valeurs catégorielles
"""

import requests
import json


def main():
    """Démontre l'utilisation de l'endpoint /model/categories"""
    
    base_url = "http://localhost:8000"
    
    print("\n" + "="*60)
    print("EXEMPLE D'UTILISATION DE L'API")
    print("="*60)
    
    # 1. Vérifier que l'API est en ligne
    print("\n[1] Vérification de l'état de l'API...")
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("✓ API en ligne")
        else:
            print("✗ API non disponible")
            return
    except requests.exceptions.ConnectionError:
        print("✗ Impossible de se connecter à l'API")
        print("Assurez-vous que l'API est démarrée sur http://localhost:8000")
        return
    
    # 2. Récupérer les valeurs catégorielles disponibles
    print("\n[2] Récupération des valeurs catégorielles disponibles...")
    response = requests.get(f"{base_url}/model/categories")
    
    if response.status_code == 200:
        categories = response.json()
        
        print(f"\n✓ Codes hôtels ({len(categories['hotCode'])} disponibles):")
        print(f"  {', '.join(categories['hotCode'][:5])}...")
        
        print(f"\n✓ Types de chambres ({len(categories['RoomTypesAgr'])} disponibles):")
        print(f"  {', '.join(categories['RoomTypesAgr'])}")
        
        print(f"\n✓ Nombres d'étoiles:")
        print(f"  {categories['NbEtoiles']}")
        
        print(f"\n✓ Nombres de chambres:")
        print(f"  {categories['RoomCount']}")
    else:
        print(f"✗ Erreur: {response.status_code}")
        return
    
    # 3. Faire une prédiction avec des valeurs valides
    print("\n[3] Exemple de prédiction avec valeurs valides...")
    
    # Charger l'exemple de requête
    with open("example_request.json", "r") as f:
        data = json.load(f)
    
    # Afficher les valeurs catégorielles utilisées
    print(f"\n  Valeurs catégorielles utilisées:")
    print(f"  - hotCode: {data['hotCode']}")
    print(f"  - RoomTypesAgr: {data['RoomTypesAgr']}")
    print(f"  - NbEtoiles: {data['NbEtoiles']}")
    print(f"  - RoomCount: {data['RoomCount']}")
    
    response = requests.post(f"{base_url}/predict", json=data, params={"threshold": 0.5})
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n✓ Prédiction réussie:")
        print(f"  - Prédiction: {'ANNULÉ' if result['prediction'] == 1 else 'NON ANNULÉ'}")
        print(f"  - Probabilité: {result['probability']:.2%}")
        print(f"  - Niveau de risque: {result['risk_level']}")
    else:
        print(f"✗ Erreur: {response.status_code}")
        print(response.json())
        return
    
    # 4. Tester avec une valeur invalide (pour démonstration)
    print("\n[4] Exemple avec une valeur INVALIDE (pour démonstration)...")
    
    invalid_data = data.copy()
    invalid_data['hotCode'] = "INVALID_CODE"  # Code hôtel invalide
    
    print(f"  Tentative avec hotCode: {invalid_data['hotCode']}")
    
    response = requests.post(f"{base_url}/predict", json=invalid_data, params={"threshold": 0.5})
    
    if response.status_code == 422:
        print(f"\n✓ Validation correcte: l'API rejette les valeurs invalides")
        error_detail = response.json()
        print(f"  Message: {error_detail['detail'][0]['msg']}")
    else:
        print(f"✗ La validation n'a pas fonctionné comme prévu")
    
    print("\n" + "="*60)
    print("✓ EXEMPLE TERMINÉ")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()

