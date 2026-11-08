# navmesh.py
class NavMesh:
    def __init__(self, cols, rows):
        self.cols = cols
        self.rows = rows
        self.graph = {}  # Diccionario de adyacencia: { (x,y): {(nx,ny): costo, ...} }
        self.build_grid()

    def build_grid(self):
        """Genera los nodos y sus conexiones (aristas) con los costos."""
        for x in range(self.cols):
            for y in range(self.rows):
                vecinos = {}
                
                # 8 direcciones posibles (ortogonales y diagonales)
                # Formato: (delta_x, delta_y, costo)
                movimientos = [
                    (0, -1, 1.0), (0, 1, 1.0), (-1, 0, 1.0), (1, 0, 1.0),       # Arriba, Abajo, Izq, Der
                    (-1, -1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (1, 1, 1.414) # Diagonales
                ]
                
                for dx, dy, costo in movimientos:
                    nx, ny = x + dx, y + dy
                    # Validar que el vecino no se salga de los límites de la matriz
                    if 0 <= nx < self.cols and 0 <= ny < self.rows:
                        vecinos[(nx, ny)] = costo
                        
                self.graph[(x, y)] = vecinos