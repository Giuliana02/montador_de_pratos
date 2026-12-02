from tree import Node
from food_data import load_foods, value

# Grupos da TACO que são fontes de proteína animal
PROTEIN_GROUPS = ["Carnes", "Ovos", "Pescados"]


def classify(food):
    """Decide em qual categoria principal o alimento entra."""
    group = food["group"]

    # Regra 1: frutas, verduras e hortaliças vão para Fibras
    if "Frutas" in group or "Verduras" in group:
        return "Fibras"

    # Regra 2: calorias que vêm de cada macronutriente
    protein_kcal = value(food, "protein_g") * 4
    carb_kcal = value(food, "carbohydrate_g") * 4
    fat_kcal = value(food, "fat_g") * 9

    highest = max(protein_kcal, carb_kcal, fat_kcal)

    # Regra extra: carnes, ovos e peixes com bastante proteína contam como Proteínas
    total = protein_kcal + carb_kcal + fat_kcal
    if total > 0 and protein_kcal / total >= 0.25:
        for group_name in PROTEIN_GROUPS:
            if group_name in group:
                return "Proteínas"

    # Regra 3: o que vence decide a categoria
    if highest == 0:
        return "Outros"          # ex.: sal, água, café sem açúcar
    if highest == protein_kcal:
        return "Proteínas"
    if highest == carb_kcal:
        return "Carboidratos"
    return "Gorduras"


def build_tree(foods):
    # Cria a árvore: Alimentação → categoria → grupo TACO → alimento.
    root = Node("Alimentação")

    for food in foods:
        category = classify(food)

        category_node = root.get_or_create_child(category)
        group_node = category_node.get_or_create_child(food["group"])
        group_node.add_child(Node(food["name"], data=food))

    return root


# Teste rápido: só roda quando você executa ESTE arquivo
if __name__ == "__main__":
    foods = load_foods()
    root = build_tree(foods)

    overall = 0
    for category in root.children:
        amount = 0
        for group in category.children:
            amount += len(group.children)
        overall += amount
        print(category.name, "→", amount, "alimentos em",
              len(category.children), "grupos")

    print("Total na árvore:", overall)    # deve mostrar 591
