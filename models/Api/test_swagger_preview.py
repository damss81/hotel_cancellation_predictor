"""
Script simple pour voir le schema price_ratio_median
"""

from schemas import ReservationInput
import json

# Recuperer le schema
schema = ReservationInput.model_json_schema()

# Afficher uniquement price_ratio_median
print("="*80)
print("SCHEMA OPENAPI - price_ratio_median")
print("="*80)
field = schema['properties']['price_ratio_median']
print(json.dumps(field, indent=2, ensure_ascii=False))

print("\n" + "="*80)
print("DANS SWAGGER UI, CELA APPARAIT COMME:")
print("="*80)
print(f"""
Champ: price_ratio_median *
Type: {field['type']}
Description: {field['description']}
Exemple: {field['example']}
Contrainte: exclusiveMinimum = {field['exclusiveMinimum']}
""")

print("\nPour voir l'interface complete:")
print("1. Lancez l'API: python main.py")
print("2. Ouvrez: http://localhost:8000/docs")
print("3. Cliquez sur POST /predict")
print("4. Cliquez sur 'Try it out'")
print("5. Vous verrez tous les champs avec leurs descriptions")

