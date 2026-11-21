# main.py
import pygame
import sys
import random
import time
from navmesh import NavMesh
from astar import calcular_ruta_astar

# --- CONSTANTES ---
COLS, ROWS = 40, 40
CELL_SIZE = 18
UI_HEIGHT = 160  # Espacio para botones y el panel de métricas
WIDTH = COLS * CELL_SIZE
HEIGHT = (ROWS * CELL_SIZE) + UI_HEIGHT
FPS = 60

# --- PALETA PRO (Dark Theme) ---
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BG_COLOR = (20, 24, 30)         # Fondo principal
GRID_LINE = (35, 41, 51)        # Líneas sutiles
WALL_COLOR = (200, 205, 215)       # Muro oscuro
SWAMP_COLOR = (88, 41, 112)     # Pantano (Morado denso)
EXPLORED_COLOR = (29, 53, 73)   # Nodos que analizó (Azul petróleo oscuro)
PATH_COLOR = (0, 255, 200)      # Ruta final (Cyan neón)
GREEN = (46, 204, 113)
RED = (231, 76, 60)
UI_BG = (15, 18, 24)
BTN_NORMAL = (45, 55, 72)
BTN_HOVER = (74, 85, 104)
BTN_ACTIVE = (241, 196, 15)
BTN_ACTION = (52, 152, 219)
TEXT_COLOR = (226, 232, 240)

def ejecutar_astar_con_metricas(malla, inicio, meta):
    """Envuelve el A* para calcular tiempos exactos para la UI."""
    start_time = time.perf_counter()
    camino, explorados = calcular_ruta_astar(malla, inicio, meta)
    end_time = time.perf_counter()
    tiempo_ms = (end_time - start_time) * 1000
    return camino, explorados, tiempo_ms

def generar_escenario_valido(malla, inicio_actual, meta_actual, dificultad, power_on):
    for intento in range(100):
        malla.limpiar_muros()
        nuevo_inicio, nueva_meta = inicio_actual, meta_actual
        
        if power_on:
            nuevo_inicio = (random.randint(0, COLS-1), random.randint(0, ROWS-1))
            nueva_meta = (random.randint(0, COLS-1), random.randint(0, ROWS-1))
            while nuevo_inicio == nueva_meta:
                nueva_meta = (random.randint(0, COLS-1), random.randint(0, ROWS-1))
                
        if dificultad == "Simple":
            for x in range(COLS):
                for y in range(ROWS):
                    if (x, y) not in (nuevo_inicio, nueva_meta) and random.random() < 0.10:
                        malla.set_terreno(x, y, 'muro')
                        
        elif dificultad == "Medio":
            for x in range(COLS):
                for y in range(ROWS):
                    if (x, y) not in (nuevo_inicio, nueva_meta):
                        rand = random.random()
                        if rand < 0.15: malla.set_terreno(x, y, 'muro')
                        elif rand < 0.18: malla.set_terreno(x, y, 'pantano') # Agrega pantanos sueltos
                                    
        elif dificultad == "Complejo":
            for _ in range(75): 
                px, py = random.randint(0, COLS-1), random.randint(0, ROWS-1)
                longitud = random.randint(10, 25)
                es_horizontal = random.choice([True, False])
                for i in range(longitud):
                    nx = px + i if es_horizontal else px
                    ny = py if es_horizontal else py + i
                    if 0 <= nx < COLS and 0 <= ny < ROWS and (nx, ny) not in (nuevo_inicio, nueva_meta):
                        malla.set_terreno(nx, ny, 'muro')
            # Ruido y pantanos
            for x in range(COLS):
                for y in range(ROWS):
                    if (x, y) not in (nuevo_inicio, nueva_meta):
                        rand = random.random()
                        if rand < 0.08: malla.set_terreno(x, y, 'muro')
                        elif rand < 0.12: malla.set_terreno(x, y, 'pantano')

        camino, exp = calcular_ruta_astar(malla, nuevo_inicio, nueva_meta)
        if camino:
            return nuevo_inicio, nueva_meta
            
    malla.limpiar_muros()
    return inicio_actual, meta_actual

def draw_text(win, text, font, color, rect, align="center"):
    text_surface = font.render(text, True, color)
    if align == "center":
        text_rect = text_surface.get_rect(center=rect.center)
    elif align == "left":
        text_rect = text_surface.get_rect(midleft=(rect.left + 10, rect.centery))
    elif align == "right":
        text_rect = text_surface.get_rect(midright=(rect.right - 10, rect.centery))
    win.blit(text_surface, text_rect)

def draw_toggle_switch(win, rect, is_on):
    color_bg = GREEN if is_on else BTN_NORMAL
    pygame.draw.rect(win, color_bg, rect, border_radius=15)
    if is_on:
        pygame.draw.circle(win, WHITE, (rect.right - 13, rect.centery), 10)
    else:
        pygame.draw.circle(win, WHITE, (rect.left + 13, rect.centery), 10)

def main():
    pygame.init()
    win = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("TB1 NavMesh A* - UI Profesional")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont('Segoe UI', 13, bold=True)
    font_metrics = pygame.font.SysFont('Consolas', 12) # Letra tipo consola para los números

    # --- RECTÁNGULOS DE LA UI ---
    # Fila 1 (Ajustados para no invadir la telemetría)
    btn_reiniciar = pygame.Rect(10, ROWS * CELL_SIZE + 15, 115, 35)
    btn_inicio = pygame.Rect(135, ROWS * CELL_SIZE + 15, 115, 35)
    btn_meta = pygame.Rect(260, ROWS * CELL_SIZE + 15, 115, 35)
    btn_pantano = pygame.Rect(385, ROWS * CELL_SIZE + 15, 120, 35)
    
    # Fila 2 (Alineados con la Fila 1)
    btn_dif_main = pygame.Rect(10, ROWS * CELL_SIZE + 65, 115, 35)
    rect_toggle_area = pygame.Rect(135, ROWS * CELL_SIZE + 65, 150, 35)
    rect_toggle_switch = pygame.Rect(240, ROWS * CELL_SIZE + 70, 45, 25) 
    btn_generar = pygame.Rect(295, ROWS * CELL_SIZE + 65, 210, 35)
    
    # Panel de métricas (Empieza exactamente 15 píxeles después del botón de pantano)
    rect_metrics = pygame.Rect(WIDTH - 200, ROWS * CELL_SIZE + 10, 185, 100)

    # Estado
    malla = NavMesh(COLS, ROWS)
    inicio = (0, 0)
    meta = (39, 39)
    camino, explorados, tiempo_ms = ejecutar_astar_con_metricas(malla, inicio, meta)
    
    modo_actual = 'muros' 
    power_on = False 
    lista_dificultades = ["Simple", "Medio", "Complejo"]
    dificultad = "Simple"
    dropdown_open = False
    dropdown_rects = []

    run = True
    while run:
        clock.tick(FPS)
        win.fill(BG_COLOR)
        
        # 1. DIBUJAR MALLA, EXPLORADOS Y CAMINO
        for x in range(COLS):
            for y in range(ROWS):
                rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                
                # Fondo base o Terreno
                if malla.terreno[(x, y)] == 'muro':
                    pygame.draw.rect(win, WALL_COLOR, rect)
                elif malla.terreno[(x, y)] == 'pantano':
                    pygame.draw.rect(win, SWAMP_COLOR, rect)
                else:
                    # Mostrar nodos que el A* tuvo que escanear (Closed Set)
                    if (x, y) in explorados:
                        pygame.draw.rect(win, EXPLORED_COLOR, rect)
                    pygame.draw.rect(win, GRID_LINE, rect, 1) # Grilla
                    
        # Ruta final
        if camino:
            for (x, y) in camino:
                if (x, y) != inicio and (x, y) != meta:
                    rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                    pygame.draw.rect(win, PATH_COLOR, rect)

        # Inicio y Meta
        pygame.draw.rect(win, GREEN, pygame.Rect(inicio[0] * CELL_SIZE, inicio[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE))
        pygame.draw.rect(win, RED, pygame.Rect(meta[0] * CELL_SIZE, meta[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE))
        
        # 2. DIBUJAR UI PRINCIPAL
        pygame.draw.rect(win, UI_BG, (0, ROWS * CELL_SIZE, WIDTH, UI_HEIGHT))
        
        color_inicio = BTN_ACTIVE if modo_actual == 'inicio' else BTN_NORMAL
        color_meta = BTN_ACTIVE if modo_actual == 'meta' else BTN_NORMAL
        color_pantano = BTN_ACTIVE if modo_actual == 'pantano' else BTN_NORMAL
        
        pygame.draw.rect(win, BTN_NORMAL, btn_reiniciar, border_radius=4)
        pygame.draw.rect(win, color_inicio, btn_inicio, border_radius=4)
        pygame.draw.rect(win, color_meta, btn_meta, border_radius=4)
        pygame.draw.rect(win, color_pantano, btn_pantano, border_radius=4)
        pygame.draw.rect(win, BTN_NORMAL, btn_dif_main, border_radius=4)
        pygame.draw.rect(win, BTN_ACTION, btn_generar, border_radius=4)
        
        draw_text(win, "Limpiar Mapa", font, TEXT_COLOR, btn_reiniciar)
        draw_text(win, "Poner Inicio", font, BLACK if modo_actual == 'inicio' else TEXT_COLOR, btn_inicio)
        draw_text(win, "Poner Meta", font, BLACK if modo_actual == 'meta' else TEXT_COLOR, btn_meta)
        draw_text(win, "Agua (Cost x3)", font, BLACK if modo_actual == 'pantano' else TEXT_COLOR, btn_pantano)
        draw_text(win, f"{dificultad}  ▼", font, TEXT_COLOR, btn_dif_main)
        draw_text(win, "GENERAR LABERINTO", font, TEXT_COLOR, btn_generar)
        
        draw_text(win, "Meta Random:", font, TEXT_COLOR, rect_toggle_area, align="left")
        draw_toggle_switch(win, rect_toggle_switch, power_on)

        # 3. DIBUJAR PANEL DE MÉTRICAS (Telemetría ABET 4)
        pygame.draw.rect(win, (25, 30, 38), rect_metrics, border_radius=8)
        pygame.draw.rect(win, (50, 60, 75), rect_metrics, 1, border_radius=8)
        draw_text(win, "TELEMETRÍA A*", font, PATH_COLOR, pygame.Rect(rect_metrics.x, rect_metrics.y + 10, rect_metrics.width, 20))
        
        # Status de la ruta
        status_txt = "RUTA ENCONTRADA" if camino else "SIN SALIDA"
        status_color = GREEN if camino else RED
        draw_text(win, status_txt, font, status_color, pygame.Rect(rect_metrics.x, rect_metrics.y + 35, rect_metrics.width, 20))
        
        # Números técnicos
        draw_text(win, f"Cálculo: {tiempo_ms:.3f} ms", font_metrics, TEXT_COLOR, pygame.Rect(rect_metrics.x, rect_metrics.y + 55, rect_metrics.width, 20))
        draw_text(win, f"Escaneos: {len(explorados)} nodos", font_metrics, TEXT_COLOR, pygame.Rect(rect_metrics.x, rect_metrics.y + 70, rect_metrics.width, 20))
        dist = len(camino) if camino else 0
        draw_text(win, f"Distancia: {dist} pasos", font_metrics, TEXT_COLOR, pygame.Rect(rect_metrics.x, rect_metrics.y + 85, rect_metrics.width, 20))

        # 4. DROPDOWN
        dropdown_rects = []
        if dropdown_open:
            for i, opc in enumerate(lista_dificultades):
                rect_opc = pygame.Rect(btn_dif_main.x, btn_dif_main.y - (35 * (3 - i)), btn_dif_main.width, 35)
                dropdown_rects.append((rect_opc, opc))
                pygame.draw.rect(win, (60, 60, 75), rect_opc)
                pygame.draw.rect(win, TEXT_COLOR, rect_opc, 1)
                draw_text(win, opc, font, TEXT_COLOR, rect_opc)
        
        pygame.display.update()

        # --- LÓGICA Y EVENTOS ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = pygame.mouse.get_pos()
                
                if dropdown_open:
                    opcion_seleccionada = False
                    for rect, opc in dropdown_rects:
                        if rect.collidepoint(pos):
                            dificultad = opc
                            dropdown_open = False
                            opcion_seleccionada = True
                            break
                    if opcion_seleccionada: continue
                    else: dropdown_open = False
                
                if pos[1] > ROWS * CELL_SIZE:
                    if btn_reiniciar.collidepoint(pos):
                        malla.limpiar_muros()
                        camino, explorados, tiempo_ms = ejecutar_astar_con_metricas(malla, inicio, meta)
                        modo_actual = 'muros'
                    elif btn_inicio.collidepoint(pos):
                        modo_actual = 'inicio' if modo_actual != 'inicio' else 'muros'
                    elif btn_meta.collidepoint(pos):
                        modo_actual = 'meta' if modo_actual != 'meta' else 'muros'
                    elif btn_pantano.collidepoint(pos):
                        modo_actual = 'pantano' if modo_actual != 'pantano' else 'muros'
                    elif btn_dif_main.collidepoint(pos):
                        dropdown_open = True
                    elif rect_toggle_switch.collidepoint(pos):
                        power_on = not power_on 
                    elif btn_generar.collidepoint(pos):
                        inicio, meta = generar_escenario_valido(malla, inicio, meta, dificultad, power_on)
                        camino, explorados, tiempo_ms = ejecutar_astar_con_metricas(malla, inicio, meta)

            # Clics en la Grilla
            botones_mouse = pygame.mouse.get_pressed()
            pos = pygame.mouse.get_pos()
            
            if pos[1] < ROWS * CELL_SIZE and not dropdown_open:
                x, y = pos[0] // CELL_SIZE, pos[1] // CELL_SIZE
                if 0 <= x < COLS and 0 <= y < ROWS:
                    if botones_mouse[0]: 
                        if modo_actual == 'muros':
                            if (x, y) != inicio and (x, y) != meta and malla.terreno[(x, y)] != 'muro': 
                                malla.set_terreno(x, y, 'muro')
                                camino, explorados, tiempo_ms = ejecutar_astar_con_metricas(malla, inicio, meta)
                        elif modo_actual == 'pantano':
                            if (x, y) != inicio and (x, y) != meta and malla.terreno[(x, y)] != 'pantano': 
                                malla.set_terreno(x, y, 'pantano')
                                camino, explorados, tiempo_ms = ejecutar_astar_con_metricas(malla, inicio, meta)
                        elif modo_actual == 'inicio':
                            if (x, y) != meta and malla.terreno[(x, y)] != 'muro':
                                inicio = (x, y)
                                camino, explorados, tiempo_ms = ejecutar_astar_con_metricas(malla, inicio, meta)
                                modo_actual = 'muros'
                        elif modo_actual == 'meta':
                            if (x, y) != inicio and malla.terreno[(x, y)] != 'muro':
                                meta = (x, y)
                                camino, explorados, tiempo_ms = ejecutar_astar_con_metricas(malla, inicio, meta)
                                modo_actual = 'muros'
                                
                    elif botones_mouse[2]:
                        if malla.terreno[(x, y)] != 'normal': 
                            malla.set_terreno(x, y, 'normal')
                            camino, explorados, tiempo_ms = ejecutar_astar_con_metricas(malla, inicio, meta)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()