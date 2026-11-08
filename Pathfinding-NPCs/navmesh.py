# navmesh.py
class NavMesh:
    def __init__(self, cols, rows):
        self.cols = cols
        self.rows = rows
        self.graph = {}  # Diccionario de adyacencia
        self.build_grid()

    def build_grid(self):
        """Genera los nodos y sus conexiones (aristas) con los costos."""
        self.graph = {} # Vaciamos el grafo en caso de un reinicio
        for x in range(self.cols):
            for y in range(self.rows):
                vecinos = {}
                
                # 8 direcciones posibles
                movimientos = [
                    (0, -1, 1.0), (0, 1, 1.0), (-1, 0, 1.0), (1, 0, 1.0),       
                    (-1, -1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (1, 1, 1.414) 
                ]
                
                for dx, dy, costo in movimientos:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.cols and 0 <= ny < self.rows:
                        vecinos[(nx, ny)] = costo
                        
                self.graph[(x, y)] = vecinos

    def agregar_obstaculo(self, x, y):
        """Bloquea un nodo eliminando sus conexiones para simular un muro."""
        if (x, y) in self.graph:
            # 1. Quitamos las conexiones de los vecinos hacia este nodo
            for vecino in self.graph[(x, y)]:
                if (x, y) in self.graph[vecino]:
                    del self.graph[vecino][(x, y)]
            # 2. Vaciamos las conexiones desde este nodo (lo aislamos)
            self.graph[(x, y)] = {}

    def quitar_obstaculo(self, x, y):
        """Restaura un nodo y sus conexiones (Borrar muro con clic derecho)."""
        # Si el nodo es actualmente un muro (diccionario vacío)
        if (x, y) in self.graph and not self.graph[(x, y)]:
            movimientos = [
                (0, -1, 1.0), (0, 1, 1.0), (-1, 0, 1.0), (1, 0, 1.0),
                (-1, -1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (1, 1, 1.414)
            ]
            vecinos = {}
            for dx, dy, costo in movimientos:
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.cols and 0 <= ny < self.rows:
                    vecinos[(nx, ny)] = costo
                    # Si el vecino no es un muro, le devolvemos la conexión hacia este nodo
                    if self.graph.get((nx, ny)): 
                        self.graph[(nx, ny)][(x, y)] = costo
            self.graph[(x, y)] = vecinos

    def limpiar_muros(self):
        """Restaura toda la malla al estado original sin obstáculos."""
        self.build_grid()