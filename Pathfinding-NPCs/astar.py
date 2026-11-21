# astar.py
import math
import heapq

def heuristica(actual, meta):
    """Distancia Euclidiana"""
    x1, y1 = actual
    x2, y2 = meta
    return math.sqrt((x1 - x2)**2 + (y1 - y2)**2)

def calcular_ruta_astar(malla, inicio, meta):
    """
    Retorna: (camino_final, nodos_explorados)
    """
    open_set = []
    heapq.heappush(open_set, (0, inicio))
    came_from = {}
    
    g_score = {nodo: float('inf') for nodo in malla.graph}
    g_score[inicio] = 0
    f_score = {nodo: float('inf') for nodo in malla.graph}
    f_score[inicio] = heuristica(inicio, meta)
    
    open_set_hash = {inicio}
    closed_set = set() # Aquí guardaremos la "memoria" del algoritmo

    while open_set:
        actual = heapq.heappop(open_set)[1]
        open_set_hash.remove(actual)
        closed_set.add(actual)

        if actual == meta:
            camino = []
            while actual in came_from:
                camino.append(actual)
                actual = came_from[actual]
            camino.append(inicio)
            camino.reverse()
            return camino, closed_set
            
        for vecino, costo in malla.graph[actual].items():
            tentative_g_score = g_score[actual] + costo
            
            if tentative_g_score < g_score[vecino]:
                came_from[vecino] = actual
                g_score[vecino] = tentative_g_score
                f_score[vecino] = tentative_g_score + heuristica(vecino, meta)
                
                if vecino not in open_set_hash:
                    heapq.heappush(open_set, (f_score[vecino], vecino))
                    open_set_hash.add(vecino)
                    
    return None, closed_set