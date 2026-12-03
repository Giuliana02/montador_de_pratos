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


def amount(food, grams, key): #Quanto de um nutriente existe na porção (regra de três)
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

    def calories_by_macro(self): #Porcentagem das calorias que vem de proteína, carboidrato e gordura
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

    def missing_categories(self): #classificar os tens e falar oque falta 
        present = []
        for food, grams in self.items:
            present.append(classify(food))

        missing = []
        for category in PLATE_CATEGORIES:
            if category not in present:
                missing.append(category)
        return missing

    def show(self): #Imprime o prato: itens, totais, origem das calorias e avaliação
        print("=" * 50)
        print(self.name.upper())
        print("=" * 50)

        if not self.items:
            print("O prato está vazio.")
            return


        #imprime na tela o relatório do prato no terminal 
        print("Itens:")
        for food, grams in self.items: #percores cada par (alimento, grama)
            kcal = amount(food, grams, "energy_kcal")
            print(f"  {grams:>5.0f} g  {food['name']:<40} {kcal:>6.0f} kcal")

        print()
        print("Totais:")
        for key, label, unit in NUTRIENTS: #percorre a lista nutrientes
            print(f"  {label:<12} {self.total(key):>8.1f} {unit}")
             # pra cada nutriente self.total(key) soma quanto dele existe no prato
        
        print()
        print("De onde vêm as calorias:")
        for macro, percentage in self.calories_by_macro().items():
            print(f"  {macro:<12} {percentage:>5.0f} %")

        print()
        missing = self.missing_categories() # vai imprimir oq falta no prato
        if missing:
            print("⚠ Falta no prato:", ", ".join(missing))
        else:
            print("✔ Prato equilibrado: tem proteína, carboidrato e fibra!")
