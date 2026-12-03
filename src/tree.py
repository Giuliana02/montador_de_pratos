class Node: #molde dos nós
    def __init__(self, name, data=None):
        self.name = name        # o que o nó representa
        self.data = data        # dicionário do alimento (só nas folhas)
        self.children = []      # começa sem filhos

    def add_child(self, child): #adicionar alimentos(filhos) ao nó
        self.children.append(child)
        return child

    def is_leaf(self): # se o nó for alimento vai devolver true 
        # é folha quando guarda um alimento
        return self.data is not None

    def get_or_create_child(self, name): #vai pegar ou criar um novo filho
        # procura um filho com esse nome
        for child in self.children:
            if child.name == name:
                return child
        # se não achou, cria um novo e adiciona
        new_node = Node(name)
        return self.add_child(new_node)
