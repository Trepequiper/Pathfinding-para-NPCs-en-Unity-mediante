# navmesh.py
class NavMesh:
    def __init__(self, cols, rows):
        self.cols = cols
        self.rows = rows
        # El terreno puede ser: 'normal', 'muro', o 'pantano'
        self.terreno = {(x, y): 'normal' for x in range(cols) for y in range(rows)}
        self.graph = {}
        self.build_grid()

    def build_grid(self):
        """Reconstruye todos los nodos inicialmente."""
        for x in range(self.cols):
            for y in range(self.rows):
                self.update_node(x, y)

    def update_node(self, x, y):
        """Actualiza las conexiones de un solo nodo de forma ultra rápida (ABET 4)."""
        if self.terreno[(x, y)] == 'muro':
            self.graph[(x, y)] = {}
        else:
            vecinos = {}
            movimientos = [
                (0, -1, 1.0), (0, 1, 1.0), (-1, 0, 1.0), (1, 0, 1.0),
                (-1, -1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (1, 1, 1.414)
            ]
            for dx, dy, costo in movimientos:
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.cols and 0 <= ny < self.rows:
                    if self.terreno[(nx, ny)] != 'muro':
                        # Si el vecino es un pantano, le multiplicamos el costo por 3
                        multiplicador = 3.0 if self.terreno[(nx, ny)] == 'pantano' else 1.0
                        vecinos[(nx, ny)] = costo * multiplicador
            self.graph[(x, y)] = vecinos

    def set_terreno(self, x, y, tipo):
        """Cambia el tipo de terreno y actualiza sus vecinos sin recalcular toda la malla."""
        if self.terreno[(x, y)] != tipo:
            self.terreno[(x, y)] = tipo
            self.update_node(x, y)
            # Actualizamos también a los vecinos para que sepan del nuevo costo/muro
            movimientos = [(0, -1), (0, 1), (-1, 0), (1, 0), (-1, -1), (1, -1), (-1, 1), (1, 1)]
            for dx, dy in movimientos:
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.cols and 0 <= ny < self.rows:
                    self.update_node(nx, ny)

    def limpiar_muros(self):
        """Devuelve todo el mapa a la normalidad."""
        for key in self.terreno:
            self.terreno[key] = 'normal'
        self.build_grid()