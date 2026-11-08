# main.py
import pygame
import sys
from navmesh import NavMesh
from astar import calcular_ruta_astar

# --- CONSTANTES ---
COLS, ROWS = 40, 40
CELL_SIZE = 18
UI_HEIGHT = 60  # Espacio extra en la parte inferior para los botones
WIDTH = COLS * CELL_SIZE
HEIGHT = (ROWS * CELL_SIZE) + UI_HEIGHT
FPS = 60

# --- COLORES ---
WHITE = (255, 255, 255)
BLACK = (30, 30, 30)
GREEN = (46, 204, 113)    # Inicio
RED = (231, 76, 60)       # Meta
BLUE = (52, 152, 219)     # Ruta
GRAY = (220, 220, 220)    # Grilla
UI_BG = (40, 40, 40)      # Fondo de la barra de herramientas
BTN_NORMAL = (100, 100, 100)
BTN_ACTIVE = (241, 196, 15) # Amarillo para saber qué botón está presionado

def draw_text(win, text, font, color, rect):
    """Función auxiliar para centrar texto dentro de un botón."""
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect(center=rect.center)
    win.blit(text_surface, text_rect)

def draw_grid_and_ui(win, font, malla, camino, inicio, meta, modo, btn_reiniciar, btn_inicio, btn_meta):
    win.fill(WHITE)
    
    # 1. DIBUJAR GRILLA Y MUROS
    for x in range(COLS):
        for y in range(ROWS):
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            if not malla.graph[(x, y)]:
                pygame.draw.rect(win, BLACK, rect)
            else:
                pygame.draw.rect(win, GRAY, rect, 1)
                
    # 2. DIBUJAR CAMINO
    if camino:
        for (x, y) in camino:
            if (x, y) != inicio and (x, y) != meta:
                rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(win, BLUE, rect)

    # 3. DIBUJAR INICIO Y META
    pygame.draw.rect(win, GREEN, pygame.Rect(inicio[0] * CELL_SIZE, inicio[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE))
    pygame.draw.rect(win, RED, pygame.Rect(meta[0] * CELL_SIZE, meta[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE))
    
    # 4. DIBUJAR BARRA DE HERRAMIENTAS Y BOTONES
    pygame.draw.rect(win, UI_BG, (0, ROWS * CELL_SIZE, WIDTH, UI_HEIGHT))
    
    # Cambiamos el color de los botones si están seleccionados
    color_inicio = BTN_ACTIVE if modo == 'inicio' else BTN_NORMAL
    color_meta = BTN_ACTIVE if modo == 'meta' else BTN_NORMAL
    
    pygame.draw.rect(win, BTN_NORMAL, btn_reiniciar, border_radius=5)
    pygame.draw.rect(win, color_inicio, btn_inicio, border_radius=5)
    pygame.draw.rect(win, color_meta, btn_meta, border_radius=5)
    
    draw_text(win, "Reiniciar Mapa", font, WHITE, btn_reiniciar)
    # Si el botón está amarillo (activo), el texto va negro para que resalte
    draw_text(win, "Elegir Inicio (Verde)", font, BLACK if modo == 'inicio' else WHITE, btn_inicio)
    draw_text(win, "Elegir Meta (Rojo)", font, BLACK if modo == 'meta' else WHITE, btn_meta)
    
    pygame.display.update()

def main():
    pygame.init()
    win = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("TB1 - NavMesh Interactivo con UI")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont('Arial', 14, bold=True)

    # Crear los rectángulos lógicos de los botones (x, y, ancho, alto)
    btn_reiniciar = pygame.Rect(20, ROWS * CELL_SIZE + 15, 140, 30)
    btn_inicio = pygame.Rect(180, ROWS * CELL_SIZE + 15, 180, 30)
    btn_meta = pygame.Rect(380, ROWS * CELL_SIZE + 15, 180, 30)

    malla = NavMesh(COLS, ROWS)
    inicio = (0, 0)
    meta = (39, 39)
    camino = calcular_ruta_astar(malla, inicio, meta)
    
    # Modos: 'muros' (por defecto), 'inicio' (moviendo el verde), 'meta' (moviendo el rojo)
    modo_actual = 'muros' 

    run = True
    while run:
        clock.tick(FPS)
        draw_grid_and_ui(win, font, malla, camino, inicio, meta, modo_actual, btn_reiniciar, btn_inicio, btn_meta)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                
            # DETECTAR CLICS INDIVIDUALES (Para los botones)
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1: # Clic izquierdo
                pos = pygame.mouse.get_pos()
                
                # Si hicimos clic en la barra inferior (UI)
                if pos[1] > ROWS * CELL_SIZE:
                    if btn_reiniciar.collidepoint(pos):
                        malla.limpiar_muros()
                        camino = calcular_ruta_astar(malla, inicio, meta)
                        modo_actual = 'muros'
                    elif btn_inicio.collidepoint(pos):
                        modo_actual = 'inicio' if modo_actual != 'inicio' else 'muros' # Activar/Desactivar
                    elif btn_meta.collidepoint(pos):
                        modo_actual = 'meta' if modo_actual != 'meta' else 'muros'
            
            # DETECTAR CLICS SOSTENIDOS (Para la grilla)
            botones_mouse = pygame.mouse.get_pressed()
            pos = pygame.mouse.get_pos()
            
            # Solo actuamos si el mouse está dentro del mapa (ignoramos si está en la barra de UI)
            if pos[1] < ROWS * CELL_SIZE:
                x, y = pos[0] // CELL_SIZE, pos[1] // CELL_SIZE
                
                if 0 <= x < COLS and 0 <= y < ROWS:
                    if botones_mouse[0]: # Clic Izquierdo en el mapa
                        if modo_actual == 'muros':
                            # Dibujar muro
                            if (x, y) != inicio and (x, y) != meta and malla.graph[(x, y)]: 
                                malla.agregar_obstaculo(x, y)
                                camino = calcular_ruta_astar(malla, inicio, meta)
                                
                        elif modo_actual == 'inicio':
                            # Mover el punto verde si la celda no es muro ni es la meta
                            if (x, y) != meta and malla.graph[(x, y)]:
                                inicio = (x, y)
                                camino = calcular_ruta_astar(malla, inicio, meta)
                                modo_actual = 'muros' # Regresamos automáticamente a dibujar muros
                                
                        elif modo_actual == 'meta':
                            # Mover el punto rojo si la celda no es muro ni es el inicio
                            if (x, y) != inicio and malla.graph[(x, y)]:
                                meta = (x, y)
                                camino = calcular_ruta_astar(malla, inicio, meta)
                                modo_actual = 'muros' # Regresamos automáticamente a dibujar muros
                                
                    elif botones_mouse[2]: # Clic Derecho (Siempre borra muros)
                        if modo_actual == 'muros' and not malla.graph[(x, y)]: 
                            malla.quitar_obstaculo(x, y)
                            camino = calcular_ruta_astar(malla, inicio, meta)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()