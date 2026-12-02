import math
import sys
from pathlib import Path

# Deixa o Python enxergar os arquivos da pasta src
sys.path.insert(0, str(Path(__file__).parent / "src"))

from flask import Flask, abort, redirect, render_template, request, url_for

from classification import build_tree, classify
from food_data import load_foods, load_photos, value
from measures import household_measure
from plate import Plate, amount, NUTRIENTS
from recursion import count_foods, find_by_path, search

app = Flask(__name__)

# Tudo é carregado uma vez só, quando o site liga
FOODS = load_foods()
ROOT = build_tree(FOODS)
PHOTOS = load_photos()
FOODS_BY_ID = {food["id"]: food for food in FOODS}

# Um prato só, guardado na memória (o site roda no seu computador, para uma pessoa)
PLATE = Plate("Meu prato")

CATEGORY_ORDER = ["Proteínas", "Carboidratos", "Fibras", "Gorduras", "Outros"]
MAX_RESULTS = 48


# ---------- Funções que preparam os dados para as páginas ----------

def photo_of(food):
    """Endereço da foto do alimento (ou None se não tiver)."""
    return PHOTOS.get(str(food["id"]))


def food_card(food):
    """Os dados de um alimento que um cartão da página precisa."""
    measure = household_measure(food)
    return {
        "id": food["id"],
        "name": food["name"],
        "photo": photo_of(food),
        "kcal": round(value(food, "energy_kcal")),
        "category": classify(food),
        "measure": measure,               # (nome, gramas) ou None
    }


def plate_summary():
    """Itens, totais e avaliação do prato, prontos para mostrar."""
    items = []
    for index, (food, grams) in enumerate(PLATE.items):
        items.append({
            "index": index,
            "name": food["name"],
            "photo": photo_of(food),
            "grams": round(grams),
            "kcal": round(amount(food, grams, "energy_kcal")),
        })

    totals = []
    for key, label, unit in NUTRIENTS:
        totals.append({"label": label, "value": PLATE.total(key), "unit": unit})

    macros = PLATE.calories_by_macro()
    return {
        "items": items,
        "drawing": plate_drawing(items) if items else None,
        "totals": totals,
        "kcal": round(PLATE.total("energy_kcal")),
        "macros": {name: round(pct) for name, pct in macros.items()},
        "missing": PLATE.missing_categories(),
    }


def plate_drawing(items, size=440):
    """Desenho do prato visto de cima: cada alimento vira uma fatia,
    do tamanho proporcional aos gramas, preenchida com a foto real."""
    center = size / 2
    radius = size * 0.36                 # a parte do prato onde fica a comida
    total = sum(item["grams"] for item in items) or 1

    # Cada fatia tem pelo menos 30 graus, para nenhum alimento sumir
    angles = [max(item["grams"] / total * 360, 30) for item in items]
    scale = 360 / sum(angles)
    angles = [a * scale for a in angles]

    slices = []
    start = -90                           # começa no topo do prato
    for index, (item, angle) in enumerate(zip(items, angles)):
        end = start + angle
        middle = math.radians((start + end) / 2)

        if len(items) == 1:
            path = None                   # um alimento só: ocupa o prato todo
        else:
            x1 = center + radius * math.cos(math.radians(start))
            y1 = center + radius * math.sin(math.radians(start))
            x2 = center + radius * math.cos(math.radians(end))
            y2 = center + radius * math.sin(math.radians(end))
            big = 1 if angle > 180 else 0
            path = (f"M{center:.1f},{center:.1f} L{x1:.1f},{y1:.1f} "
                    f"A{radius:.1f},{radius:.1f} 0 {big} 1 {x2:.1f},{y2:.1f} Z")

        # A foto fica centrada no meio da fatia e grande o bastante para cobri-la
        photo_size = radius * 2
        cx = center + radius * 0.45 * math.cos(middle) * (len(items) > 1)
        cy = center + radius * 0.45 * math.sin(middle) * (len(items) > 1)
        slices.append({
            "id": f"fatia{index}",
            "path": path,
            "photo": item["photo"],
            "name": item["name"],
            "x": round(cx - photo_size / 2, 1),
            "y": round(cy - photo_size / 2, 1),
            "photo_size": round(photo_size, 1),
        })
        start = end

    return {"size": size, "center": center, "radius": radius, "slices": slices}


@app.context_processor
def shared_values():
    # Valores que TODAS as páginas usam (o botão "Meu prato" do topo)
    return {"plate_count": len(PLATE.items),
            "plate_kcal": round(PLATE.total("energy_kcal"))}


@app.template_filter("br")
def brazilian_number(number, decimals=1):
    # 52.8 → "52,8"
    return f"{number:.{decimals}f}".replace(".", ",")


# ---------- As páginas ----------

@app.route("/")
def home():
    categories = []
    for name in CATEGORY_ORDER:
        node = find_by_path(ROOT, [name])
        if node is None:
            continue
        examples = [food_card(leaf.data) for leaf in search(node, "")[:3]]
        categories.append({"name": name, "count": count_foods(node),
                           "examples": examples})
    return render_template("home.html", categories=categories,
                           plate=plate_summary())


@app.route("/categorias/")
@app.route("/categorias/<path:path>")
def categories(path=""):
    names = [part for part in path.split("/") if part]
    node = find_by_path(ROOT, names)
    if node is None:
        abort(404)

    # Filhos que são categorias/grupos (não alimentos)
    groups = []
    for child in node.children:
        if not child.is_leaf():
            first = search(child, "")
            groups.append({"name": child.name,
                           "path": "/".join(names + [child.name]),
                           "count": count_foods(child),
                           "photo": photo_of(first[0].data) if first else None})

    # Alimentos deste nível (sem os crus que não se comem crus)
    foods = []
    for child in node.children:
        if child.is_leaf() and search(child, ""):
            foods.append(food_card(child.data))

    crumbs = []
    for i, name in enumerate(names):
        crumbs.append({"name": name, "path": "/".join(names[: i + 1])})

    return render_template("categories.html", node=node, groups=groups,
                           foods=foods, crumbs=crumbs)


@app.route("/buscar")
def find():
    term = request.args.get("q", "").strip()
    results = []
    total = 0
    if term:
        found = search(ROOT, term)
        total = len(found)
        results = [food_card(node.data) for node in found[:MAX_RESULTS]]
    return render_template("search.html", term=term, results=results,
                           total=total, limit=MAX_RESULTS)


@app.route("/prato")
def plate_page():
    return render_template("plate.html", plate=plate_summary())


@app.route("/prato/adicionar", methods=["POST"])
def plate_add():
    food = FOODS_BY_ID.get(request.form.get("food_id", type=int))
    if food is None:
        abort(400)

    text = request.form.get("quantity", "").strip().replace(",", ".")
    try:
        quantity = float(text)
    except ValueError:
        quantity = 0
    if quantity <= 0:
        return redirect(request.referrer or url_for("home"))

    measure = household_measure(food)
    if request.form.get("mode") == "units" and measure is not None:
        grams = quantity * measure[1]
    else:
        grams = quantity

    PLATE.add(food, grams)
    return redirect(request.referrer or url_for("plate_page"))


@app.route("/prato/remover/<int:index>", methods=["POST"])
def plate_remove(index):
    if 0 <= index < len(PLATE.items):
        PLATE.items.pop(index)
    return redirect(url_for("plate_page"))


@app.route("/prato/limpar", methods=["POST"])
def plate_clear():
    PLATE.items.clear()
    return redirect(url_for("plate_page"))


if __name__ == "__main__":
    print("Abra no navegador: http://127.0.0.1:5000")
    app.run(debug=True)
