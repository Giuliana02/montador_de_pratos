# Medidas caseiras: quanto pesa, em média, uma unidade de alimento.
# Os valores são APROXIMADOS: o peso real varia de unidade para unidade.
# Cada linha: (palavras que o nome do alimento precisa ter, nome da medida, gramas)
HOUSEHOLD_MEASURES = [
    (["ovo", "inteiro"], "ovo", 50),
    (["ovo", "clara"], "clara", 30),
    (["ovo", "gema"], "gema", 17),
    (["pão", "francês"], "pão", 50),
]


def household_measure(food):
    """Devolve (nome da medida, gramas) se o alimento tiver medida caseira.
    Se não tiver, devolve None."""
    name = food["name"].lower().replace(",", " ").replace("/", " ")
    words = name.split()

    for required_words, measure_name, grams in HOUSEHOLD_MEASURES:
        has_all = True
        for word in required_words:
            if word not in words:
                has_all = False
        if has_all:
            return measure_name, grams
    return None


# Teste rápido: só roda quando você executa ESTE arquivo
if __name__ == "__main__":
    examples = [
        "Ovo, de galinha, inteiro, frito",
        "Ovo, de galinha, clara, cozida/10minutos",
        "Maionese, tradicional com ovos",
        "Pão, trigo, francês",
        "Arroz, integral, cozido",
    ]
    for name in examples:
        print(name, "→", household_measure({"name": name}))
