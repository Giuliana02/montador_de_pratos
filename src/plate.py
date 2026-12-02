from classification import classify
from food_data import value

# Nutrientes que o prato vai mostrar: (chave no JSON, nome bonito, unidade)
NUTRIENTS = [
    ("energy_kcal", "Energia", "kcal"),
    ("protein_g", "Proteína", "g"),               #constantes
    ("carbohydrate_g", "Carboidrato", "g"),
    ("fiber_g", "Fibra", "g"),
    ("fat_g", "Gordura", "g"),
    ("sodium_mg", "Sódio", "mg"),
]

# Categorias que um prato equilibrado deve ter
PLATE_CATEGORIES = ["Proteínas", "Carboidratos", "Fibras"]


def amount(food, grams, key):
    """Quanto de um nutriente existe na porção (regra de três)."""
    factor = grams / food["reference_g"]
    return value(food, key) * factor


class Plate:
    def __init__(self, name="Meu prato"):
        self.name = name          # nome do prato
        self.items = []           # lista de pares (alimento, gramas)

    def add(self, food, grams):
        """Coloca um alimento no prato com a quantidade em gramas."""
        self.items.append((food, grams))   #tuplas

    def total(self, key):
        """Soma um nutriente de todos os itens do prato."""
        result = 0.0
        for food, grams in self.items:
            result += amount(food, grams, key)
        return result

    def calories_by_macro(self):
        """Porcentagem das calorias que vem de proteína, carboidrato e gordura."""
        protein_kcal = self.total("protein_g") * 4
        carb_kcal = self.total("carbohydrate_g") * 4
        fat_kcal = self.total("fat_g") * 9
        total = protein_kcal + carb_kcal + fat_kcal

        if total == 0:                # prato vazio: evita dividir por zero
            return {"Proteína": 0, "Carboidrato": 0, "Gordura": 0}

        return {
            "Proteína": protein_kcal / total * 100,
            "Carboidrato": carb_kcal / total * 100,
            "Gordura": fat_kcal / total * 100,
        }

    def missing_categories(self):
        """Lista as categorias (Proteínas, Carboidratos, Fibras) que o prato não tem."""
        present = []
        for food, grams in self.items:
            present.append(classify(food))

        missing = []
        for category in PLATE_CATEGORIES:
            if category not in present:
                missing.append(category)
        return missing

    def show(self):
        """Imprime o prato: itens, totais, origem das calorias e avaliação."""
        print("=" * 50)
        print(self.name.upper())
        print("=" * 50)

        if not self.items:
            print("O prato está vazio.")
            return

        print("Itens:")
        for food, grams in self.items:
            kcal = amount(food, grams, "energy_kcal")
            print(f"  {grams:>5.0f} g  {food['name']:<40} {kcal:>6.0f} kcal")

        print()
        print("Totais:")
        for key, label, unit in NUTRIENTS:
            print(f"  {label:<12} {self.total(key):>8.1f} {unit}")

        print()
        print("De onde vêm as calorias:")
        for macro, percentage in self.calories_by_macro().items():
            print(f"  {macro:<12} {percentage:>5.0f} %")

        print()
        missing = self.missing_categories()
        if missing:
            print("⚠ Falta no prato:", ", ".join(missing))
        else:
            print("✔ Prato equilibrado: tem proteína, carboidrato e fibra!")


# Teste rápido: só roda quando você executa ESTE arquivo
if __name__ == "__main__":
    from classification import build_tree
    from food_data import load_foods
    from recursion import search

    root = build_tree(load_foods())

    def get_food(name):
        """Busca na árvore e devolve o dicionário do primeiro alimento encontrado."""
        results = search(root, name)
        if not results:
            print("Não encontrei:", name)
            return None
        return results[0].data

    plate = Plate("Almoço de teste")
    plate.add(get_food("Arroz, integral, cozido"), 150)
    plate.add(get_food("Feijão, carioca, cozido"), 100)
    plate.add(get_food("Frango, peito, sem pele, grelhado"), 120)
    plate.add(get_food("Alface, crespa, crua"), 30)
    plate.show()

    print()
    plate2 = Plate("Prato sem salada")
    plate2.add(get_food("Frango, peito, sem pele, grelhado"), 120)
    plate2.show()
