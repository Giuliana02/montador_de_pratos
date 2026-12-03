from classification import build_tree
from food_data import load_foods

# Grupos em que faz sentido comer o alimento cru
RAW_EDIBLE_GROUPS = ["Frutas", "Verduras", "Nozes"]


def hide_from_search(food):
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
    # Mostra a árvore com recuo. Para de descer depois de max_level.
    if level > max_level:             # caso base: fundo demais, para aqui
        return

    print("    " * level + node.name)

    for child in node.children:       # passo recursivo: cada filho
        display(child, level + 1, max_level)


def count_foods(node):
    # Conta quantos alimentos (folhas) existem abaixo deste nó.
    if node.is_leaf():                # caso base: é um alimento
        return 1

    total = 0
    for child in node.children:       # passo recursivo: soma os filhos
        total += count_foods(child)
    return total


def search(node, term):
    # Devolve uma lista com os alimentos cujo nome contém TODAS as palavras do termo
    # (assim "arroz integral" acha "Arroz, integral, cozido").
    # Alimentos crus que não se comem crus ficam de fora.
    found = []

    if node.is_leaf():                # caso base: é um alimento
        name = node.name.lower()
        words = term.lower().split()
        if all(word in name for word in words) and not hide_from_search(node.data):
            found.append(node)
        return found

    for child in node.children:       # passo recursivo: procura nos filhos
        found += search(child, term)
    return found


def find_by_path(node, names):
    """Desce pela árvore seguindo uma lista de nomes, por exemplo
    ["Fibras", "Frutas e derivados"]. Devolve o nó, ou None se não existir."""
    if not names:                     # caso base: caminho acabou, é este nó
        return node

    for child in node.children:       # passo recursivo: desce no filho certo
        if child.name == names[0]:
            return find_by_path(child, names[1:])
    return None                       # nenhum filho com esse nome


# Teste rápido: só roda quando você executa ESTE arquivo
if __name__ == "__main__":
    root = build_tree(load_foods())

    print("=== Árvore (só até os grupos) ===")
    display(root, max_level=2)

    print()
    print("=== Contagem ===")
    print("Total:", count_foods(root))        # deve mostrar 591
    for category in root.children:
        print(category.name, "→", count_foods(category))

    print()
    print("=== Busca por 'frango' (sem os crus) ===")
    for node in search(root, "frango"):
        print("-", node.name)

    print()
    print("=== Busca por 'cru' (só devem sobrar frutas, verduras e castanhas) ===")
    for node in search(root, "cru"):
        print("-", node.name)
