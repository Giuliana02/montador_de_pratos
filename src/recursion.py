from classification import build_tree
from food_data import load_foods

# Grupos em que faz sentido comer o alimento cru
RAW_EDIBLE_GROUPS = ["Frutas", "Verduras", "Nozes"]


def hide_from_search(food): #Funçao que vai esconder os alimentos que não se comem crus 
    # True se o alimento é cru e não é fruta, verdura ou castanha
    words = food["name"].lower().replace(",", " ").split()
    is_raw = "cru" in words or "crua" in words or "crus" in words or "cruas" in words

    if not is_raw:
        return False

    for group in RAW_EDIBLE_GROUPS:
        if group in food["group"]:
            return False        # cru, mas pode: fruta, verdura, castanha
    return True                 # cru e não pode: carne, arroz, feijão...


def display(node, level=0, max_level=99):
    #funçao mostrar que vai receber uma caixa, o andar onde ela esta e o ultimo andar permitido 
    if level > max_level:             # caso base: fundo demais, para aqui
        return

    print("    " * level + node.name)

    for child in node.children:      
        # passo recursivo: para cada filho que estiver dentro dessa caixa
        # chame a mesma função novamente 
        display(child, level + 1, max_level)


def count_foods(node):
    # Conta quantos alimentos (folhas) existem abaixo deste nó.
    if node.is_leaf():                # caso base: é um alimento
        return 1

    total = 0
    for child in node.children:       # passo recursivo: soma os filhos
        total += count_foods(child)
    return total


def search(node, term): #cria a funçao de busca 
    # Devolve uma lista com os alimentos cujo nome contém TODAS as palavras do termo
    found = []

    if node.is_leaf():                # caso base: é um alimento
        name = node.name.lower()
        words = term.lower().split()
        if all(word in name for word in words) and not hide_from_search(node.data):
            found.append(node)
        return found
    # passo recursivo: procura nos filhos
    for child in node.children:   #se nao for folha (é caixa)      
        found += search(child, term) #faça a mesma coisa no filho e junte o que ele achou á lista
    return found


def find_by_path(node, names): #funçao achar pelo caminho 
    # -> acha uma caixa seguindo um caminho de nomes
    if not names:                     # caso base: se a lista estiver vazia, devolva esta caixa 
        return node

    for child in node.children:       # passo recursivo: se ainda ha nomes na lista, para cada filho
        if child.name == names[0]:    # se o nome do filho for igual ao 1° nome da lista
            return find_by_path(child, names[1:])
             # desca para esse filho e continue a busca com o resta da lista 
    return None                     


 devem sobrar frutas, verduras e castanhas) ===")
    for node in search(root, "cru"):
        print("-", node.name)
