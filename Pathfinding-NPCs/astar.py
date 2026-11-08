import math
import heapq

def heuristica(actual, meta):
    """Calcula la distancia Euclidiana entre dos nodos (x, y)."""
    x1, y1 = actual
    x2, y2 = meta
    return math.sqrt((x1 - x2)**2 + (y1 - y2)**2)

def calcular_ruta_astar(malla, inicio, meta):
    """
    Ejecuta el algoritmo A* sobre el NavMesh.
    Retorna la lista de nodos (camino) o None si no hay ruta.
    """
    # Cola de prioridad que almacena (f_score, nodo)
    open_set = []
    heapq.heappush(open_set, (0, inicio))
    
    # Diccionario para reconstruir el camino final
    came_from = {}
    
    # G-Score: Costo real desde el inicio hasta un nodo n
    g_score = {nodo: float('inf') for nodo in malla.graph}
    g_score[inicio] = 0
    
    # F-Score: g_score + heurística (costo estimado total)
    f_score = {nodo: float('inf') for nodo in malla.graph}
    f_score[inicio] = heuristica(inicio, meta)
    
    # Set auxiliar para búsquedas rápidas de qué hay en el open_set
    open_set_hash = {inicio}
    
    while open_set:
        # Extraemos el nodo con el menor f_score
        actual = heapq.heappop(open_set)[1]
        open_set_hash.remove(actual)
        
        # Si llegamos a la meta, reconstruimos el camino hacia atrás
        if actual == meta:
            camino = []
            while actual in came_from:
                camino.append(actual)
                actual = came_from[actual]
            camino.append(inicio)
            camino.reverse()
            return camino
            
        # Explorar vecinos
        for vecino, costo in malla.graph[actual].items():
            # Costo tentativo para llegar al vecino
            tentative_g_score = g_score[actual] + costo
            
            # Si encontramos un camino más corto hacia este vecino
            if tentative_g_score < g_score[vecino]:
                came_from[vecino] = actual
                g_score[vecino] = tentative_g_score
                f_score[vecino] = tentative_g_score + heuristica(vecino, meta)
                
                if vecino not in open_set_hash:
                    heapq.heappush(open_set, (f_score[vecino], vecino))
                    open_set_hash.add(vecino)
                    
    return None # No se encontró ruta