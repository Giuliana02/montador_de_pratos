from classification import build_tree, classify
from food_data import load_foods, value
from measures import household_measure
from plate import Plate, amount
from recursion import count_foods, hide_from_search, search
from tree import Node


# ---------- Ferramenta para criar alimentos de mentira nos testes ----------

def fake_food(name="Teste", group="Teste", kcal=100.0,
              protein=0.0, carbohydrate=0.0, fat=0.0, fiber=0.0):
    """Cria um alimento no mesmo formato da TACO, com os valores que eu quiser."""
    return {
        "id": 0,
        "name": name,
        "group": group,
        "reference_g": 100,
        "nutrients": {
            "energy_kcal": kcal,
            "protein_g": protein,
            "carbohydrate_g": carbohydrate,
            "fiber_g": fiber,
            "fat_g": fat,
            "sodium_mg": None,
        },
    }


# ---------- Etapa 1: a classe Node ----------

def test_get_or_create_child_does_not_duplicate():
    root = Node("Alimentação")
    first = root.get_or_create_child("Proteínas")
    second = root.get_or_create_child("Proteínas")
    assert len(root.children) == 1
    assert first is second


def test_is_leaf():
    category = Node("Proteínas")
    food = Node("Frango", data={"name": "Frango"})
    assert category.is_leaf() is False
    assert food.is_leaf() is True


# ---------- Etapa 2: os dados ----------

def test_loads_591_foods():
    assert len(load_foods()) == 591


def test_no_food_without_calories():
    for food in load_foods():
        assert food["nutrients"]["energy_kcal"] is not None


def test_empty_value_becomes_zero():
    food = fake_food()
    assert value(food, "sodium_mg") == 0.0      # sodium_mg é None
    assert value(food, "energy_kcal") == 100.0


# ---------- Etapa 3 e 7: a classificação ----------

def test_classifies_each_category():
    chicken = fake_food(group="Carnes e derivados", protein=32, fat=2.5)
    rice = fake_food(group="Cereais e derivados", protein=2.6,
                     carbohydrate=25.8, fat=1)
    olive_oil = fake_food(group="Gorduras e óleos", fat=100)
    lettuce = fake_food(group="Verduras, hortaliças e derivados", carbohydrate=1.7)
    salt = fake_food(group="Miscelâneas", kcal=0)

    assert classify(chicken) == "Proteínas"
    assert classify(rice) == "Carboidratos"
    assert classify(olive_oil) == "Gorduras"
    assert classify(lettuce) == "Fibras"
    assert classify(salt) == "Outros"


def test_egg_counts_as_protein():
    # Ovo frito: mais calorias de gordura, mas é do grupo Ovos (Etapa 7)
    egg = fake_food(group="Ovos e derivados", protein=15.6,
                    carbohydrate=1.2, fat=18.6)
    assert classify(egg) == "Proteínas"


def test_bacon_stays_fat():
    # Grupo Carnes, mas a proteína é menos de 25% das calorias
    bacon = fake_food(group="Carnes e derivados", protein=11, fat=60)
    assert classify(bacon) == "Gorduras"


def test_tree_has_all_foods():
    root = build_tree(load_foods())
    assert count_foods(root) == 591


# ---------- Etapa 4: recursividade ----------

def test_count_and_search_in_small_tree():
    root = Node("Alimentação")
    proteins = root.get_or_create_child("Proteínas")
    meats = proteins.get_or_create_child("Carnes e derivados")
    meats.add_child(Node("Frango, grelhado",
                         data=fake_food("Frango, grelhado", "Carnes")))
    meats.add_child(Node("Frango, cru",
                         data=fake_food("Frango, cru", "Carnes")))

    assert count_foods(root) == 2
    found = search(root, "FRANGO")                    # maiúsculas também valem
    assert len(found) == 1                            # o cru fica escondido
    assert found[0].name == "Frango, grelhado"


def test_hide_raw_foods():
    raw_meat = fake_food("Carne, bovina, almôndegas, cruas", "Carnes e derivados")
    raw_tomato = fake_food("Tomate, com semente, cru", "Verduras, hortaliças e derivados")
    cream_cracker = fake_food("Biscoito, salgado, cream cracker", "Cereais e derivados")

    assert hide_from_search(raw_meat) is True
    assert hide_from_search(raw_tomato) is False
    assert hide_from_search(cream_cracker) is False


# ---------- Etapa 5: o prato ----------

def test_portion_rule_of_three():
    rice = fake_food(kcal=124)
    assert amount(rice, 150, "energy_kcal") == 186.0


def test_plate_total():
    plate = Plate()
    plate.add(fake_food(kcal=124, protein=2.6), 150)
    plate.add(fake_food(kcal=76, protein=4.8), 100)
    assert round(plate.total("energy_kcal"), 1) == 262.0
    assert round(plate.total("protein_g"), 1) == 8.7


def test_empty_plate_does_not_break():
    plate = Plate()
    assert plate.total("energy_kcal") == 0
    assert plate.calories_by_macro() == {"Proteína": 0, "Carboidrato": 0, "Gordura": 0}


def test_missing_categories():
    plate = Plate()
    plate.add(fake_food(group="Carnes e derivados", protein=32), 120)
    assert plate.missing_categories() == ["Carboidratos", "Fibras"]


# ---------- Etapa 6: medidas caseiras ----------

def test_egg_measure():
    assert household_measure({"name": "Ovo, de galinha, inteiro, frito"}) == ("ovo", 50)
    assert household_measure({"name": "Maionese, tradicional com ovos"}) is None
