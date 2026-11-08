# main.py
import pygame
import sys
import time
from navmesh import NavMesh
from astar import calcular_ruta_astar

# Constantes de la interfaz
COLS, ROWS = 40, 40
CELL_SIZE = 18  # Tamaño de cada cuadradito en píxeles
WIDTH, HEIGHT = COLS * CELL_SIZE, ROWS * CELL_SIZE
FPS = 60

# Colores (RGB)
WHITE = (255, 255, 255)
BLACK = (30, 30, 30)      # Obstáculos / Muros
GREEN = (46, 204, 113)    # Inicio (NPC)
RED = (231, 76, 60)       # Meta
BLUE = (52, 152, 219)     # Ruta calculada
GRAY = (220, 220, 220)    # Líneas de la grilla

def draw_grid(win, malla, camino, inicio, meta):
    win.fill(WHITE)
    
    # 1. Dibujar todas las celdas (y pintar de negro los obstáculos)
    for x in range(COLS):
        for y in range(ROWS):
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            # Si el nodo no tiene conexiones, significa que es un muro (obstáculo)
            if not malla.graph[(x, y)]:
                pygame.draw.rect(win, BLACK, rect)
            else:
                pygame.draw.rect(win, GRAY, rect, 1) # Dibuja solo el borde
                
    # 2. Dibujar el camino encontrado por el A*
    if camino:
        for (x, y) in camino:
            if (x, y) != inicio and (x, y) != meta:
                rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(win, BLUE, rect)

    # 3. Dibujar Inicio y Meta por encima de todo
    pygame.draw.rect(win, GREEN, pygame.Rect(inicio[0] * CELL_SIZE, inicio[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE))
    pygame.draw.rect(win, RED, pygame.Rect(meta[0] * CELL_SIZE, meta[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE))
    
    pygame.display.update()

def main():
    pygame.init()
    win = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("TB1 Complejidad Algorítmica - NavMesh A* Dinámico")
    clock = pygame.time.Clock()

    malla = NavMesh(COLS, ROWS)
    inicio = (0, 0)
    meta = (39, 39)
    
    # Cálculo inicial
    camino = calcular_ruta_astar(malla, inicio, meta)

    run = True
    while run:
        clock.tick(FPS)
        draw_grid(win, malla, camino, inicio, meta)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            
            # Detectar clic izquierdo sostenido para dibujar muros
            if pygame.mouse.get_pressed()[0]:
                pos = pygame.mouse.get_pos()
                x, y = pos[0] // CELL_SIZE, pos[1] // CELL_SIZE
                
                # Evitar poner muros encima del inicio o la meta
                if 0 <= x < COLS and 0 <= y < ROWS:
                    if (x, y) != inicio and (x, y) != meta:
                        # Solo recalcular si la celda aún no era un muro
                        if malla.graph[(x, y)]: 
                            malla.agregar_obstaculo(x, y)
                            start = time.time()
                            camino = calcular_ruta_astar(malla, inicio, meta)
                            tiempo_ms = (time.time() - start) * 1000
                            print(f"🔄 Ruta recalculada en {tiempo_ms:.2f} ms")
                            
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()