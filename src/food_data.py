# Dados: TACO 4ª ed. (NEPA/UNICAMP, 2011), via github.com/raulfdm/taco-api
import json
from pathlib import Path

# Endereço do arquivo com os alimentos da TACO
# estão em maiúsculo porque são variáveis que não mudam, são constantes
PROJECT_FOLDER = Path(__file__).parent.parent
JSON_PATH = PROJECT_FOLDER / "data" / "foods.json"
PHOTOS_PATH = PROJECT_FOLDER / "data" / "food_photos.json"


def load_foods():
    # Abre o foods.json e devolve a lista com todos os alimentos.
    # encoding="utf-8" serve para ler os acentos das palavras dos alimentos corretamente
    # Alimentos sem caloria (energy_kcal vazia) ficam de fora.
    with open(JSON_PATH, encoding="utf-8") as file:
        all_foods = json.load(file)

    foods = []
    for food in all_foods:
        if food["nutrients"]["energy_kcal"] is not None:
            foods.append(food)
    return foods


def load_photos():
    # Devolve um dicionário: id do alimento (texto) → endereço da foto.
    with open(PHOTOS_PATH, encoding="utf-8") as file:
        data = json.load(file)

    photos = {}
    for food_id, info in data.items():
        photos[food_id] = info["photo"]
    return photos


def value(food, key):
    # Devolve o valor de um nutriente como número.
    # Se o valor estiver vazio (None) ou for texto (ex.: "Tr"), devolve 0.0.
    number = food["nutrients"].get(key)
    if isinstance(number, (int, float)):
        return float(number)
    return 0.0


# Teste rápido: só roda quando você executa ESTE arquivo
if __name__ == "__main__":
    foods = load_foods()
    print("Total de alimentos:", len(foods))    # deve mostrar 591

    first = foods[0]
    print("Primeiro alimento:", first["name"])
    print("Energia (kcal):", value(first, "energy_kcal"))
    print("Proteína (g):", value(first, "protein_g"))

    # Conta quantos alimentos têm algum nutriente vazio
    with_empty = 0
    for food in foods:
        for number in food["nutrients"].values():
            if not isinstance(number, (int, float)):
                with_empty += 1
                break
    print("Alimentos com algum valor vazio:", with_empty)
