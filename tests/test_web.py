import sys
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).parent.parent))

from web import app, PLATE, FOODS_BY_ID


def client():
    PLATE.items.clear()                 # cada teste começa com o prato vazio
    return app.test_client()


def test_paginas_abrem():
    c = client()
    for url in ["/", "/categorias/", "/buscar?q=arroz", "/prato"]:
        assert c.get(url).status_code == 200


def test_navegar_pela_arvore():
    c = client()
    page = c.get("/categorias/" + quote("Fibras/Frutas e derivados"))
    assert page.status_code == 200
    assert "Maçã, Fuji" in page.get_data(as_text=True)
    assert c.get("/categorias/Nada").status_code == 404


def test_adicionar_e_remover_do_prato():
    c = client()
    c.post("/prato/adicionar", data={"food_id": 1, "quantity": "150", "mode": "grams"})
    assert len(PLATE.items) == 1
    assert PLATE.items[0][1] == 150

    c.post("/prato/remover/0")
    assert PLATE.items == []


def test_ovo_em_unidades():
    c = client()
    egg_id = next(i for i, f in FOODS_BY_ID.items()
                  if f["name"].startswith("Ovo, de galinha, inteiro, cozido"))
    c.post("/prato/adicionar", data={"food_id": egg_id, "quantity": "2", "mode": "units"})
    assert PLATE.items[0][1] == 100          # 2 ovos × 50 g


def test_quantidade_invalida_e_ignorada():
    c = client()
    for bad in ["abc", "-5", "0", ""]:
        c.post("/prato/adicionar", data={"food_id": 1, "quantity": bad, "mode": "grams"})
    assert PLATE.items == []
