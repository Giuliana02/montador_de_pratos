class Node:
    def __init__(self, name, data=None):
        self.name = name        # o que o nó representa
        self.data = data        # dicionário do alimento (só nas folhas)
        self.children = []      # começa sem filhos

    def add_child(self, child):
        self.children.append(child)
        return child

    def is_leaf(self):
        # é folha quando guarda um alimento
        return self.data is not None

    def get_or_create_child(self, name):
        # procura um filho com esse nome
        for child in self.children:
            if child.name == name:
                return child
        # se não achou, cria um novo e adiciona
        new_node = Node(name)
        return self.add_child(new_node)


# Teste rápido: só roda quando você executa ESTE arquivo
if __name__ == "__main__":
    root = Node("Alimentação")

    proteins = root.get_or_create_child("Proteínas")
    again = root.get_or_create_child("Proteínas")

    print("Filhos da raiz:", len(root.children))       # deve mostrar 1
    print("É o mesmo nó?", proteins is again)           # deve mostrar True

    chicken = proteins.add_child(Node("Frango", data={"name": "Frango"}))
    print("Proteínas é folha?", proteins.is_leaf())     # deve mostrar False
    print("Frango é folha?", chicken.is_leaf())         # deve mostrar True
