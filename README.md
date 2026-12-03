# 🍽️ Montador de Pratos

Programa em Python para montar pratos e calcular os nutrientes de cada refeição,
usando os alimentos da **Tabela Brasileira de Composição de Alimentos (TACO)**.

Os alimentos são organizados numa **árvore**, e a busca e a navegação são feitas
com **funções recursivas**.

O código (arquivos, classes, funções e variáveis) está em inglês; os textos
mostrados na tela, os comentários e as docstrings estão em português.

---

## O que o programa faz

- Organiza **591 alimentos** da TACO em categorias: Proteínas, Carboidratos,
  Gorduras, Fibras e Outros.
- Busca alimentos pelo nome, ou navega pelas categorias (útil para montar a salada).
- Monta um prato com a quantidade de cada alimento em **gramas** ou em **unidades**
  (ovo, clara, gema, pão francês).
- Calcula o total do prato: **calorias, proteína, carboidrato, fibra, gordura e sódio**.
- Mostra de onde vêm as calorias (% de proteína, carboidrato e gordura).
- Avisa se falta alguma categoria para o prato ser equilibrado.

---

## Como rodar

### Versão on-line (GitHub Pages)

Acesse: **https://giuliana02.github.io/montador_de_pratos/**

Não precisa instalar nada. A página usa o **PyScript**, que roda o Python
dentro do navegador: a árvore, a busca recursiva, a classificação e o
cálculo do prato são os mesmos arquivos da pasta `src`. Na primeira visita,
o carregamento leva alguns segundos.

### Versão no terminal

Requisito: **Python 3.10 ou mais recente** (não precisa instalar nenhuma biblioteca).

```
python main.py
```

Exemplo de uso:

```
========= MONTADOR DE PRATOS =========
1. Ver categorias de alimentos
2. Buscar alimento
3. Adicionar alimento ao prato
4. Ver meu prato
5. Remover alimento do prato
0. Sair
```

---

## Estrutura do projeto

```
montador_de_pratos/
├── data/
│   ├── foods.json          # os alimentos da TACO
│   └── food_photos.json    # a foto de cada alimento
├── src/
│   ├── tree.py             # classe Node: cada "caixinha" da árvore
│   ├── food_data.py        # carrega o JSON e lê os nutrientes com segurança
│   ├── classification.py   # decide a categoria e monta a árvore
│   ├── recursion.py        # funções recursivas: display, count_foods e search
│   ├── plate.py            # classe Plate: soma os nutrientes do prato
│   ├── measures.py         # medidas caseiras (1 ovo ≈ 50 g)
│   └── drawing.py          # desenho do prato com as fotos
├── static/style.css        # cores, fontes e layout do site
├── index.html              # página do GitHub Pages (PyScript)
├── app.py                  # Python que monta as páginas dentro do navegador
├── pyscript.toml           # arquivos que o PyScript carrega (src e data)
├── main.py                 # menu interativo no terminal
├── .nojekyll               # avisa o GitHub Pages para servir os arquivos como estão
├── .gitignore
└── README.md
```

---

## Como funciona

### A árvore

```
Alimentação                      ← raiz
├── Proteínas                    ← categoria
│   ├── Carnes e derivados       ← grupo da TACO
│   │   ├── Frango, peito, sem pele, grelhado   ← alimento (folha)
│   │   └── ...
│   └── Ovos e derivados
├── Carboidratos
├── Gorduras
├── Fibras
└── Outros
```

Cada caixinha é um objeto da classe `Node`, que tem um `name`, uma lista de
`children` e, quando é um alimento, os `data` nutricionais.

### A recursividade

As funções do arquivo `recursion.py` (e a navegação do menu) chamam a si mesmas
para descer pela árvore. Todas seguem o mesmo molde:

- **caso base:** chegou num alimento (folha), então para;
- **passo recursivo:** chama a mesma função para cada filho.

Por isso elas funcionam com qualquer quantidade de níveis.

### A classificação

1. Frutas, verduras e hortaliças → **Fibras**.
2. Carnes, ovos e peixes em que a proteína fornece pelo menos 25% das calorias
   → **Proteínas**.
3. Os demais: vence o macronutriente que mais fornece calorias
   (proteína × 4, carboidrato × 4, gordura × 9 kcal por grama).
4. Alimentos sem nenhum macronutriente (ex.: sal) → **Outros**.

### O cálculo do prato

A TACO informa os valores por 100 g. Para cada alimento do prato:

```
nutriente da porção = valor da TACO × (gramas ÷ 100)
```

Depois, o programa soma todos os itens.

---

## Decisões e limitações

- **6 alimentos** da TACO não têm valor de calorias (ex.: leite integral,
  iogurte de abacaxi) e foram deixados de fora. Por isso são 591 e não 597.
- Quando um nutriente está vazio na tabela, o programa usa **0**. Na maioria dos
  casos isso está correto (ex.: carne não tem fibra).
- Alimentos **crus** que não se comem crus (carne, arroz, feijão) ficam escondidos
  da busca. Frutas, verduras e castanhas cruas continuam aparecendo.
- O peso das **medidas caseiras** é uma média aproximada.
- O prato **não é salvo**: ao fechar o programa, ele é perdido.
- As fotos são carregadas da internet (Unsplash, Wikimedia Commons e TudoGostoso), então o site precisa de conexão para mostrá-las. Os créditos e licenças de cada foto estão em `data/food_photos.json`.

## Ideias para o futuro

- Guardar o prato entre uma visita e outra.

- Salvar os pratos em arquivo.
- Sinônimos na busca (ex.: "suíno" → "porco").
- Mostrar minerais (cálcio, ferro, potássio) usando a versão completa da TACO.
- Cadastrar produtos de marca, buscando no Open Food Facts.

---

## Fonte dos dados

Tabela Brasileira de Composição de Alimentos – **TACO**, 4ª edição revisada e
ampliada. NEPA – UNICAMP, Campinas, 2011. Dados organizados pelo projeto
[TACO API](https://github.com/raulfdm/taco-api).
