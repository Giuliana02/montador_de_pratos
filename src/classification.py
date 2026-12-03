from tree import Node #importa a classe
from food_data import load_foods, value #importa as funções 

# Grupos da TACO que são fontes de proteína animal
PROTEIN_GROUPS = ["Carnes", "Ovos", "Pescados"]


def classify(food): #Decide a categoria do alimento
    group = food["group"] #classifica e monta a arvore 

    # Regra 1: frutas, verduras e hortaliças vão para Fibras
    if "Frutas" in group or "Verduras" in group:
        return "Fibras"

    # Regra 2: calcula quantas calorias que vêm de cada macronutriente
    protein_kcal = value(food, "protein_g") * 4 #multiplica as gramas da proteina
    carb_kcal = value(food, "carbohydrate_g") * 4 #multiplica as gramas do carboidrato 
    fat_kcal = value(food, "fat_g") * 9 #multiplica as gramas da gordura 

    highest = max(protein_kcal, carb_kcal, fat_kcal)

    # Regra extra: carnes, ovos e peixes com bastante proteína contam como Proteínas
    # Pra ser proteina tem que passar em 2 condições 
    total = protein_kcal + carb_kcal + fat_kcal
    if total > 0 and protein_kcal / total >= 0.25: 
        # proteina tem que dar pelo menos 25% das calorias
        for group_name in PROTEIN_GROUPS:
            if group_name in group: # o alimento tem que ser do grupo proteinas 
                return "Proteínas"

    # Regra 3: se não for a pergunta anterior - o alimento vai para o macro que tiver +Kcal
    if highest == 0:
        return "Outros"          # ex.: sal, água, café sem açúcar
    if highest == protein_kcal:
        return "Proteínas"
    if highest == carb_kcal:
        return "Carboidratos"
    return "Gorduras"


def build_tree(foods):  # Monta a árvore de 4 níveis: Alimentação → categoria → grupo TACO → alimento.
    root = Node("Alimentação") #cria a primeira caixa da arvore -> a raiz 

    for food in foods: # passa pelos 591 alimentos
        category = classify(food) #descobre a categoria 
        
        # cria a caixa do alimento com os nomes dos nutrientes e coloca dentro do grupo
        category_node = root.get_or_create_child(category)
        group_node = category_node.get_or_create_child(food["group"])
        group_node.add_child(Node(food["name"], data=food))
        # cria a caixa do alimento com os nomes dos nutrientes e coloca dentro do grupo 

    return root
