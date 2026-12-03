# Dados da TACO 4ª ed. (NEPA/UNICAMP, 2011), via github.com/raulfdm/taco-api
import json
from pathlib import Path

# Endereço do arquivo com os alimentos da TACO
# estão em maiúsculo porque são variáveis que não mudam, são constantes
PROJECT_FOLDER = Path(__file__).parent.parent
JSON_PATH = PROJECT_FOLDER / "data" / "foods.json"
PHOTOS_PATH = PROJECT_FOLDER / "data" / "food_photos.json"


def load_foods():  # Abre o foods.json e devolve a lista com todos os alimentos.
    # Alimentos sem caloria (energy_kcal vazia) ficam de fora.
    with open(JSON_PATH, encoding="utf-8") as file:
        # encoding="utf-8" serve para ler os acentos das palavras dos alimentos corretamente
        all_foods = json.load(file)

    foods = []
    for food in all_foods:
        if food["nutrients"]["energy_kcal"] is not None:
            foods.append(food)
    return foods


def load_photos(): # le a foto de cada alimento em guarda em data 
    # Devolve um dicionário: id do alimento (texto) → endereço da foto.
    with open(PHOTOS_PATH, encoding="utf-8") as file:
        data = json.load(file)

    photos = {} # dicionario vazio 
    for food_id, info in data.items():
        #percorre o data
        photos[food_id] = info["photo"] 
        #pega só o link da foto, guarda no novo dicionario, usando o Id do alimento como chave 
    return photos 


def value(food, key): #  lê um nutriente, devolve o valor como número.
    # Se o valor estiver vazio (None) ou for texto (ex.: "Tr"), devolve 0.0.
    number = food["nutrients"].get(key)
    if isinstance(number, (int, float)):
        return float(number)
    return 0.0
