import sys
from pathlib import Path

# Deixa o Python enxergar os arquivos da pasta src
sys.path.insert(0, str(Path(__file__).parent / "src"))

from classification import build_tree
from food_data import load_foods, value
from measures import household_measure
from plate import Plate
from recursion import count_foods, display, hide_from_search, search

MAX_RESULTS = 20      # máximo de alimentos mostrados numa busca


# ---------- Funções que conversam com o usuário ----------

def read_number(message):
    """Pergunta até o usuário digitar um número maior que zero."""
    while True:
        text = input(message).strip().replace(",", ".")
        try:
            number = float(text)
        except ValueError:
            print("  ⚠ Digite um número, por exemplo: 150")
            continue
        if number <= 0:
            print("  ⚠ O número precisa ser maior que zero.")
            continue
        return number


def choose_option(message, maximum):
    """Pergunta até o usuário digitar um número inteiro entre 0 e maximum."""
    while True:
        text = input(message).strip()
        if text.isdigit() and 0 <= int(text) <= maximum:
            return int(text)
        print(f"  ⚠ Digite um número de 0 a {maximum}.")


def show_results(results):
    """Mostra os alimentos encontrados, numerados a partir de 1."""
    for number, node in enumerate(results, start=1):
        kcal = value(node.data, "energy_kcal")
        print(f"  {number:>2}. {node.name:<50} {kcal:>5.0f} kcal/100 g")


def ask_and_search(root):
    """Pede um termo, busca na árvore e devolve a lista de resultados."""
    term = input("Digite o nome do alimento: ").strip()
    if not term:
        print("  ⚠ Você não digitou nada.")
        return []

    results = search(root, term)

    if not results:
        print(f"  Nenhum alimento encontrado com '{term}'.")
        return []

    if len(results) > MAX_RESULTS:
        print(f"  Encontrei {len(results)} alimentos. Mostrando os "
              f"{MAX_RESULTS} primeiros; seja mais específico para filtrar.")
        results = results[:MAX_RESULTS]

    show_results(results)
    return results


# ---------- Uma função para cada opção do menu ----------

def option_view_tree(root):
    display(root, max_level=2)
    print()
    print("Total de alimentos:", count_foods(root))


def option_search(root):
    ask_and_search(root)


def choose_by_search(root):
    """Busca pelo nome e deixa o usuário escolher um alimento da lista."""
    results = ask_and_search(root)
    if not results:
        return None

    choice = choose_option("Número do alimento (0 para cancelar): ", len(results))
    if choice == 0:
        return None
    return results[choice - 1]


def navigate(node):
    """Mostra os filhos do nó e deixa o usuário descer pela árvore
    até escolher um alimento. Devolve o alimento, ou None se voltar."""
    if node.is_leaf():                # caso base: chegou num alimento
        return node

    # Monta a lista do que mostrar (sem os crus que não se comem crus)
    options = []
    for child in node.children:
        if child.is_leaf() and hide_from_search(child.data):
            continue
        options.append(child)

    while True:
        print()
        print(f"--- {node.name} ---")
        for number, child in enumerate(options, start=1):
            if child.is_leaf():
                kcal = value(child.data, "energy_kcal")
                print(f"  {number:>3}. {child.name:<50} {kcal:>5.0f} kcal/100 g")
            else:
                print(f"  {number:>3}. {child.name}")

        choice = choose_option("Escolha um número (0 para voltar): ", len(options))
        if choice == 0:
            return None

        result = navigate(options[choice - 1])   # passo recursivo: desce
        if result is not None:
            return result
        # se voltou (None), mostra este nível de novo


def ask_amount(food):
    """Pergunta a quantidade em gramas ou, se houver, em unidades."""
    measure = household_measure(food)

    if measure is not None:
        measure_name, grams_per_unit = measure
        print("1. Em gramas")
        print(f"2. Em unidades (1 {measure_name} ≈ {grams_per_unit} g)")
        mode = choose_option("Como quer informar a quantidade? ", 2)
        if mode == 2:
            units = read_number(f"Quantas unidades de {measure_name}? ")
            return units * grams_per_unit

    return read_number(f"Quantos gramas de '{food['name']}'? ")


def option_add(root, plate):
    print("1. Buscar pelo nome")
    print("2. Escolher pela lista de categorias (ex.: Fibras → verduras para a salada)")
    mode = choose_option("Como quer encontrar o alimento? (0 para cancelar): ", 2)

    if mode == 0:
        print("  Cancelado.")
        return
    if mode == 1:
        node = choose_by_search(root)
    else:
        node = navigate(root)

    if node is None:
        print("  Cancelado.")
        return

    food = node.data
    grams = ask_amount(food)
    plate.add(food, grams)
    print(f"  ✔ {grams:.0f} g de {food['name']} adicionado ao prato.")


def option_remove(plate):
    if not plate.items:
        print("  O prato está vazio.")
        return

    for number, (food, grams) in enumerate(plate.items, start=1):
        print(f"  {number:>2}. {grams:>5.0f} g  {food['name']}")

    choice = choose_option("Número do item para remover (0 para cancelar): ",
                           len(plate.items))
    if choice == 0:
        print("  Cancelado.")
        return

    food, grams = plate.items.pop(choice - 1)
    print(f"  ✔ {food['name']} removido do prato.")


# ---------- O programa principal ----------

def main():
    print("Carregando alimentos...")
    root = build_tree(load_foods())
    plate = Plate("Meu prato")

    while True:
        print()
        print("========= MONTADOR DE PRATOS =========")
        print("1. Ver categorias de alimentos")
        print("2. Buscar alimento")
        print("3. Adicionar alimento ao prato")
        print("4. Ver meu prato")
        print("5. Remover alimento do prato")
        print("0. Sair")
        option = choose_option("Escolha uma opção: ", 5)
        print()

        if option == 1:
            option_view_tree(root)
        elif option == 2:
            option_search(root)
        elif option == 3:
            option_add(root, plate)
        elif option == 4:
            plate.show()
        elif option == 5:
            option_remove(plate)
        elif option == 0:
            print("Até logo! 👋")
            break


if __name__ == "__main__":
    main()
