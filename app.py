# Versão do site que roda DENTRO do navegador, com o PyScript.
# Usa os mesmos arquivos da pasta src (árvore, recursão, classificação e prato).
import html
import json
import os
import sys
from urllib.parse import quote, unquote

sys.path.insert(0, os.path.abspath("src"))

from classification import build_tree, classify
from drawing import plate_drawing
from food_data import load_foods, load_photos, value
from measures import household_measure
from plate import Plate, amount, NUTRIENTS
from recursion import count_foods, find_by_path, search

# Tudo é carregado uma vez só, quando a página abre
FOODS = load_foods()
ROOT = build_tree(FOODS)
PHOTOS = load_photos()
FOODS_BY_ID = {food["id"]: food for food in FOODS}
PLATE = Plate("Meu prato")

CATEGORY_ORDER = ["Proteínas", "Carboidratos", "Fibras", "Gorduras", "Outros"]
MAX_RESULTS = 48


# ---------- Pequenas ajudas ----------

def esc(text):
    """Protege um texto antes de colocá-lo dentro do HTML."""
    return html.escape(str(text), quote=True)


def br(number, decimals=1):
    """52.8 → "52,8" """
    return f"{number:.{decimals}f}".replace(".", ",")


def plural(count, word):
    return f"{count} {word}" + ("" if count == 1 else "s")


def photo_of(food):
    return PHOTOS.get(str(food["id"]))


def category_link(names):
    """Endereço (dentro da página) de um nó da árvore."""
    return "#/categorias/" + "/".join(quote(name) for name in names)


# ---------- Pedaços de HTML ----------

def food_card(food):
    """Cartão de um alimento, com foto e o formulário para colocar no prato."""
    photo = photo_of(food)
    measure = household_measure(food)
    image = (f'<img src="{esc(photo)}" alt="{esc(food["name"])}" loading="lazy">'
             if photo else '<div class="sem-foto" aria-hidden="true"></div>')

    if measure:
        unit = (f'<select name="mode" aria-label="Unidade">'
                f'<option value="units">{esc(measure[0])} (≈{measure[1]} g)</option>'
                f'<option value="grams">gramas</option></select>')
        placeholder = "1"
    else:
        unit = '<input type="hidden" name="mode" value="grams"><span class="unidade">g</span>'
        placeholder = "100"

    return f'''
<article class="cartao">
  {image}
  <div class="cartao-corpo">
    <h3>{esc(food["name"])}</h3>
    <p class="detalhe">{round(value(food, "energy_kcal"))} kcal / 100 g · {esc(classify(food))}</p>
    <form class="adicionar" data-id="{food["id"]}">
      <label class="quantidade"><span class="sr">Quantidade</span>
        <input type="text" inputmode="decimal" name="quantity" value="{placeholder}" required></label>
      {unit}
      <button type="submit">Adicionar</button>
    </form>
  </div>
</article>'''


def plate_svg(items):
    """O prato visto de cima, com uma fatia (foto real) para cada alimento."""
    d = plate_drawing(items)
    size, c, r = d["size"], d["center"], d["radius"]
    names = ", ".join(item["name"] for item in items)

    clips, images, lines = [], [], []
    for f in d["slices"]:
        clip = ""
        if f["path"]:
            clips.append(f'<clipPath id="{f["id"]}"><path d="{f["path"]}"/></clipPath>')
            clip = f'clip-path="url(#{f["id"]})"'
            lines.append(f'<path d="{f["path"]}" fill="none" stroke="#f7f2ea" '
                         f'stroke-width="5" stroke-linejoin="round"/>')
        images.append(f'<image href="{esc(f["photo"] or "")}" x="{f["x"]}" y="{f["y"]}" '
                      f'width="{f["photo_size"]}" height="{f["photo_size"]}" '
                      f'preserveAspectRatio="xMidYMid slice" {clip}/>')

    return f'''
<figure class="prato-desenho">
<svg viewBox="0 0 {size} {size}" role="img" aria-label="Prato montado com: {esc(names)}">
  <defs>
    <radialGradient id="ceramica" cx="45%" cy="40%" r="60%">
      <stop offset="0%" stop-color="#fffdf8"/><stop offset="80%" stop-color="#f1eadf"/><stop offset="100%" stop-color="#e2d6c3"/>
    </radialGradient>
    <radialGradient id="sombra-interna" cx="50%" cy="50%" r="50%">
      <stop offset="88%" stop-color="rgba(0,0,0,0)"/><stop offset="100%" stop-color="rgba(60,40,20,0.22)"/>
    </radialGradient>
    {"".join(clips)}
    <clipPath id="miolo"><circle cx="{c}" cy="{c}" r="{r}"/></clipPath>
  </defs>
  <circle cx="{c + 6}" cy="{c + 12}" r="{size * 0.47}" fill="rgba(60,40,20,0.25)"/>
  <circle cx="{c}" cy="{c}" r="{size * 0.47}" fill="url(#ceramica)" stroke="#d9cbb4" stroke-width="2"/>
  <circle cx="{c}" cy="{c}" r="{r + 8}" fill="#f7f2ea" stroke="#e6dccb" stroke-width="2"/>
  <g clip-path="url(#miolo)">
    {"".join(images)}
    {"".join(lines)}
    <circle cx="{c}" cy="{c}" r="{r}" fill="url(#sombra-interna)"/>
  </g>
</svg>
</figure>'''


def plate_items():
    items = []
    for index, (food, grams) in enumerate(PLATE.items):
        items.append({"index": index, "name": food["name"], "photo": photo_of(food),
                      "grams": round(grams),
                      "kcal": round(amount(food, grams, "energy_kcal"))})
    return items


def plate_summary():
    """Prato desenhado, itens, totais, origem das calorias e avaliação."""
    items = plate_items()

    rows = "".join(f'''
  <li>
    {f'<img src="{esc(i["photo"])}" alt="">' if i["photo"] else ""}
    <span class="item-nome">{esc(i["name"])} · {i["grams"]} g</span>
    <span class="item-kcal">{i["kcal"]} kcal</span>
    <button class="remover" type="button" data-remover="{i["index"]}" aria-label="Remover {esc(i["name"])}">Remover</button>
  </li>''' for i in items)

    totals = [f'<div class="total destaque"><p>Energia</p><p class="numero">'
              f'{round(PLATE.total("energy_kcal"))}</p><p>kcal</p></div>']
    for key, label, unit in NUTRIENTS[1:]:
        totals.append(f'<div class="total"><p>{label}</p><p class="numero">'
                      f'{br(PLATE.total(key))}</p><p>{unit}</p></div>')

    bars = "".join(
        f'<div class="barra-linha"><span>{name}</span><div class="barra">'
        f'<div style="width: {round(pct)}%"></div></div><b>{round(pct)}%</b></div>'
        for name, pct in PLATE.calories_by_macro().items())

    missing = PLATE.missing_categories()
    verdict = (f'<p class="aviso">Falta no prato: {esc(", ".join(missing))}</p>' if missing
               else '<p class="ok">Prato equilibrado: tem proteína, carboidrato e fibra</p>')

    return f'''
<div class="prato-layout">
  {plate_svg(items)}
  <div class="prato-detalhes">
    <ul class="itens">{rows}</ul>
    <div class="totais">{"".join(totals)}</div>
    <div class="macros"><p class="macros-titulo">De onde vêm as calorias</p>{bars}</div>
    {verdict}
  </div>
</div>'''


EMPTY_PLATE = ('<p class="lead">Seu prato está vazio. Comece pelas '
               '<a href="#/categorias">categorias</a> ou pela <a href="#/buscar">busca</a>.</p>')


# ---------- As páginas ----------

def page_home():
    categories = []
    for name in CATEGORY_ORDER:
        node = find_by_path(ROOT, [name])
        if node is None:
            continue
        first = search(node, "")
        categories.append((name, count_foods(node), photo_of(first[0].data) if first else ""))

    items = plate_items()
    if len(items) >= 4:
        balls = [(i["photo"], i["name"].split(",")[0] + f' · {i["grams"]} g') for i in items[:4]]
    else:
        balls = [(photo, name) for name, _, photo in categories[:4]]
    hero = "".join(f'<figure class="bola"><img src="{esc(p)}" alt=""><figcaption>{esc(t)}</figcaption></figure>'
                   for p, t in balls)

    cards = "".join(f'''
        <a class="categoria {"grande" if i == 0 else ""}" href="{category_link([name])}">
          <img src="{esc(photo)}" alt="">
          <span class="categoria-nome">{name}</span>
          <span class="detalhe">{plural(count, "alimento")}</span>
        </a>''' for i, (name, count, photo) in enumerate(categories))

    return f'''
<section class="heroi largura">
  <div class="heroi-texto">
    <p class="sobretitulo">TABELA TACO · 591 ALIMENTOS</p>
    <h1>Monte um prato equilibrado, alimento por alimento.</h1>
    <p class="lead">Escolha o que vai no prato, diga quantos gramas (ou quantos ovos) e veja na hora as calorias, a proteína, o carboidrato e a fibra.</p>
    <div class="acoes">
      <a class="botao" href="#/categorias">Montar meu prato</a>
      <a href="#/buscar">ou buscar um alimento →</a>
    </div>
  </div>
  <div class="heroi-prato">{hero}</div>
</section>

<section class="faixa">
  <div class="largura com-menu">
    <nav class="menu-lateral" aria-label="Menu do montador">
      <p class="menu-titulo">Menu</p>
      <a href="#/categorias"><span>1</span>Ver categorias</a>
      <a href="#/buscar"><span>2</span>Buscar alimento</a>
      <a href="#/categorias"><span>3</span>Adicionar ao prato</a>
      <a href="#/prato"><span>4</span>Ver meu prato</a>
      <a href="#/prato"><span>5</span>Remover alimento</a>
    </nav>
    <div class="conteudo">
      <h2>Escolha por categoria</h2>
      <div class="grade-categorias">{cards}</div>
    </div>
  </div>
</section>

<section class="largura bloco">
  <h2>Seu prato agora</h2>
  {plate_summary() if PLATE.items else EMPTY_PLATE}
</section>

<section class="faixa-terracota">
  <div class="largura linha">
    <h2>Pronto para montar o seu?</h2>
    <a class="botao claro" href="#/categorias">Começar agora</a>
  </div>
</section>'''


def page_categories(names):
    node = find_by_path(ROOT, names)
    if node is None:
        return page_not_found()

    groups = []
    for child in node.children:
        if not child.is_leaf():
            first = search(child, "")
            photo = photo_of(first[0].data) if first else ""
            groups.append(f'''
      <a class="grupo" href="{category_link(names + [child.name])}">
        {f'<img src="{esc(photo)}" alt="">' if photo else ""}
        <span class="categoria-nome">{esc(child.name)}</span>
        <span class="detalhe">{plural(count_foods(child), "alimento")}</span>
      </a>''')

    foods = [food_card(child.data) for child in node.children
             if child.is_leaf() and search(child, "")]

    trail = ['<a href="#/categorias">Alimentação</a>']
    for i, name in enumerate(names):
        trail.append(f'<a href="{category_link(names[: i + 1])}">{esc(name)}</a>')

    return f'''
<section class="largura bloco">
  <nav class="trilha" aria-label="Caminho na árvore">{" › ".join(trail)}</nav>
  <h1 class="titulo-pagina">{esc(node.name)}</h1>
  {f'<div class="grade-grupos">{"".join(groups)}</div>' if groups else ""}
  {f'<div class="grade-cartoes">{"".join(foods)}</div>' if foods else ""}
</section>'''


def page_search(term):
    results = ""
    if term:
        found = search(ROOT, term)
        if found:
            note = f" · mostrando os {MAX_RESULTS} primeiros" if len(found) > MAX_RESULTS else ""
            cards = "".join(food_card(node.data) for node in found[:MAX_RESULTS])
            results = (f'<p class="detalhe">{plural(len(found), "resultado")} para '
                       f'“{esc(term)}”{note}</p><div class="grade-cartoes">{cards}</div>')
        else:
            results = f'<p class="lead">Nenhum alimento encontrado com “{esc(term)}”.</p>'

    return f'''
<section class="largura bloco">
  <h1 class="titulo-pagina">Buscar alimento</h1>
  <form class="busca">
    <label class="sr" for="q">Nome do alimento</label>
    <input id="q" type="search" name="q" value="{esc(term)}" placeholder="ex.: ovo, tomate, salmão">
    <button type="submit">Buscar</button>
  </form>
  {results}
</section>'''


def page_plate():
    body = (plate_summary() + '<button class="link" type="button" data-limpar="1">Esvaziar o prato</button>'
            if PLATE.items else EMPTY_PLATE)
    return f'<section class="largura bloco"><h1 class="titulo-pagina">Meu prato</h1>{body}</section>'


def page_not_found():
    return ('<section class="largura bloco"><h1 class="titulo-pagina">Página não encontrada</h1>'
            '<p class="lead"><a href="#/">Voltar para o início</a></p></section>')


def render(route):
    """Escolhe a página pelo endereço depois do #. Ex.: "#/categorias/Fibras"."""
    route = route.lstrip("#")
    path, _, query = route.partition("?")
    parts = [unquote(p) for p in path.split("/") if p]

    if not parts:
        return page_home()
    if parts[0] == "categorias":
        return page_categories(parts[1:])
    if parts[0] == "buscar":
        term = ""
        for pair in query.split("&"):
            key, _, val = pair.partition("=")
            if key == "q":
                term = unquote(val.replace("+", " "))
        return page_search(term.strip())
    if parts[0] == "prato":
        return page_plate()
    return page_not_found()


def pill_text():
    count = len(PLATE.items)
    return f'Meu prato · {plural(count, "item").replace("items", "itens")} · {round(PLATE.total("energy_kcal"))} kcal'


# ---------- Ligação com o navegador (só roda dentro da página) ----------

def start():
    from pyscript import document, window
    from pyodide.ffi import create_proxy

    def save_plate():
        try:
            data = [[food["id"], grams] for food, grams in PLATE.items]
            window.localStorage.setItem("prato", json.dumps(data))
        except Exception:
            pass

    def load_plate():
        try:
            saved = window.localStorage.getItem("prato")
            for food_id, grams in json.loads(saved or "[]"):
                if food_id in FOODS_BY_ID:
                    PLATE.add(FOODS_BY_ID[food_id], grams)
        except Exception:
            pass

    def update_pill():
        document.getElementById("pilula").textContent = pill_text()

    def show(scroll_top=True):
        document.getElementById("app").innerHTML = render(window.location.hash)
        update_pill()
        if scroll_top:
            window.scrollTo(0, 0)

    def toast(message):
        box = document.getElementById("toast")
        box.textContent = message
        box.classList.add("visivel")
        window.setTimeout(create_proxy(lambda: box.classList.remove("visivel")), 2200)

    def on_submit(event):
        form = event.target
        if form.classList.contains("busca"):
            event.preventDefault()
            term = form.querySelector("[name=q]").value.strip()
            window.location.hash = "#/buscar?q=" + quote(term)
        elif form.classList.contains("adicionar"):
            event.preventDefault()
            food = FOODS_BY_ID.get(int(form.dataset.id))
            text = form.querySelector("[name=quantity]").value.strip().replace(",", ".")
            try:
                quantity = float(text)
            except ValueError:
                quantity = 0
            if food is None or quantity <= 0:
                toast("⚠ Digite uma quantidade maior que zero")
                return
            measure = household_measure(food)
            mode = form.querySelector("[name=mode]").value
            grams = quantity * measure[1] if (mode == "units" and measure) else quantity
            PLATE.add(food, grams)
            save_plate()
            form.reset()
            update_pill()
            toast(f"✔ {food['name']} foi para o prato")
            # Na lista de alimentos a página NÃO é redesenhada: você continua no mesmo lugar

    def on_click(event):
        target = event.target.closest("[data-remover], [data-limpar]")
        if not target or not hasattr(target, "hasAttribute"):   # clicou fora dos botões (o JavaScript devolve null)
            return
        if target.hasAttribute("data-remover"):
            index = int(target.getAttribute("data-remover"))
            if 0 <= index < len(PLATE.items):
                PLATE.items.pop(index)
        else:
            PLATE.items.clear()
        save_plate()
        show(scroll_top=False)

    load_plate()
    document.addEventListener("submit", create_proxy(on_submit))
    document.addEventListener("click", create_proxy(on_click))
    window.addEventListener("hashchange", create_proxy(lambda event: show()))
    show()
    document.getElementById("carregando").remove()


if sys.platform == "emscripten":      # verdadeiro só quando roda no navegador
    start()
