# main.py
import pygame
import sys
import random
from navmesh import NavMesh
from astar import calcular_ruta_astar

# --- CONSTANTES ---
COLS, ROWS = 40, 40
CELL_SIZE = 18
UI_HEIGHT = 140  # Espacio ampliado para que la lista desplegable tenga lugar
WIDTH = COLS * CELL_SIZE
HEIGHT = (ROWS * CELL_SIZE) + UI_HEIGHT
FPS = 60

# --- COLORES ---
WHITE = (255, 255, 255)
BLACK = (30, 30, 30)
GREEN = (46, 204, 113)    
RED = (231, 76, 60)       
BLUE = (52, 152, 219)     
GRAY = (220, 220, 220)    
UI_BG = (40, 40, 40)      
BTN_NORMAL = (90, 90, 90)
BTN_HOVER = (120, 120, 120)
BTN_ACTIVE = (241, 196, 15)   
BTN_ACTION = (52, 152, 219)   

def generar_escenario_valido(malla, inicio_actual, meta_actual, dificultad, power_on):
    """Genera muros aleatorios con balance real y garantiza solución."""
    for intento in range(100):
        malla.limpiar_muros()
        nuevo_inicio = inicio_actual
        nueva_meta = meta_actual
        
        if power_on:
            nuevo_inicio = (random.randint(0, COLS-1), random.randint(0, ROWS-1))
            nueva_meta = (random.randint(0, COLS-1), random.randint(0, ROWS-1))
            while nuevo_inicio == nueva_meta:
                nueva_meta = (random.randint(0, COLS-1), random.randint(0, ROWS-1))
                
        # --- NUEVO BALANCE DE DIFICULTAD ---
        if dificultad == "Simple":
            # 10% de bloques dispersos (Muy fácil)
            for x in range(COLS):
                for y in range(ROWS):
                    if (x, y) not in (nuevo_inicio, nueva_meta) and random.random() < 0.10:
                        malla.agregar_obstaculo(x, y)
                        
        elif dificultad == "Medio":
            # 18% de bloques (Ruido moderado, sin colapsar el mapa)
            for x in range(COLS):
                for y in range(ROWS):
                    if (x, y) not in (nuevo_inicio, nueva_meta) and random.random() < 0.18:
                        malla.agregar_obstaculo(x, y)
                                    
        elif dificultad == "Complejo":
            # Auténtico Laberinto: 75 paredes entrecruzadas + 10% de ruido
            for _ in range(75): 
                px, py = random.randint(0, COLS-1), random.randint(0, ROWS-1)
                longitud = random.randint(10, 25)
                es_horizontal = random.choice([True, False])
                for i in range(longitud):
                    nx = px + i if es_horizontal else px
                    ny = py if es_horizontal else py + i
                    if 0 <= nx < COLS and 0 <= ny < ROWS and (nx, ny) not in (nuevo_inicio, nueva_meta):
                        malla.agregar_obstaculo(nx, ny)
            
            # Añadimos un poco de ruido para cerrar atajos obvios
            for x in range(COLS):
                for y in range(ROWS):
                    if (x, y) not in (nuevo_inicio, nueva_meta) and random.random() < 0.10:
                        malla.agregar_obstaculo(x, y)

        camino = calcular_ruta_astar(malla, nuevo_inicio, nueva_meta)
        if camino:
            print(f"✅ Mapa '{dificultad}' generado en {intento + 1} intento(s).")
            return nuevo_inicio, nueva_meta, camino
            
    print("⚠️ No se encontró escenario viable tras 100 intentos. Limpiando mapa.")
    malla.limpiar_muros()
    return inicio_actual, meta_actual, calcular_ruta_astar(malla, inicio_actual, meta_actual)

def draw_text(win, text, font, color, rect, align="center"):
    text_surface = font.render(text, True, color)
    if align == "center":
        text_rect = text_surface.get_rect(center=rect.center)
    else: # Left align
        text_rect = text_surface.get_rect(midleft=(rect.left + 10, rect.centery))
    win.blit(text_surface, text_rect)

def draw_toggle_switch(win, rect, is_on):
    """Dibuja un interruptor ON/OFF estilo GitHub."""
    color_bg = GREEN if is_on else GRAY
    pygame.draw.rect(win, color_bg, rect, border_radius=15)
    
    # Dibuja el círculo blanco interior (deslizado a la derecha o izquierda)
    if is_on:
        pygame.draw.circle(win, WHITE, (rect.right - 13, rect.centery), 10)
    else:
        pygame.draw.circle(win, WHITE, (rect.left + 13, rect.centery), 10)

def main():
    pygame.init()
    win = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("TB1 - Generador A* | Toggle & Dropdown UI")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont('Arial', 13, bold=True)

    # --- RECTÁNGULOS DE LA UI ---
    # Fila 1
    btn_reiniciar = pygame.Rect(20, ROWS * CELL_SIZE + 15, 140, 35)
    btn_inicio = pygame.Rect(180, ROWS * CELL_SIZE + 15, 180, 35)
    btn_meta = pygame.Rect(380, ROWS * CELL_SIZE + 15, 180, 35)
    
    # Fila 2
    btn_dif_main = pygame.Rect(20, ROWS * CELL_SIZE + 70, 140, 35)
    rect_toggle_area = pygame.Rect(180, ROWS * CELL_SIZE + 70, 180, 35) # Área de texto
    rect_toggle_switch = pygame.Rect(310, ROWS * CELL_SIZE + 75, 50, 25) # El switch visual
    btn_generar = pygame.Rect(380, ROWS * CELL_SIZE + 70, 180, 35)

    # Variables de Estado
    malla = NavMesh(COLS, ROWS)
    inicio = (0, 0)
    meta = (39, 39)
    camino = calcular_ruta_astar(malla, inicio, meta)
    
    modo_actual = 'muros' 
    power_on = False 
    
    # Variables de Lista Desplegable
    lista_dificultades = ["Simple", "Medio", "Complejo"]
    dificultad = "Simple"
    dropdown_open = False
    dropdown_rects = [] # Almacenará los rectángulos de las opciones cuando se abra

    run = True
    while run:
        clock.tick(FPS)
        
        # --- RENDERIZADO VISUAL ---
        win.fill(WHITE)
        
        # 1. Grilla y Muros
        for x in range(COLS):
            for y in range(ROWS):
                rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                if not malla.graph[(x, y)]:
                    pygame.draw.rect(win, BLACK, rect)
                else:
                    pygame.draw.rect(win, GRAY, rect, 1)
                    
        # 2. Camino
        if camino:
            for (x, y) in camino:
                if (x, y) != inicio and (x, y) != meta:
                    rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                    pygame.draw.rect(win, BLUE, rect)

        # 3. Inicio y Meta
        pygame.draw.rect(win, GREEN, pygame.Rect(inicio[0] * CELL_SIZE, inicio[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE))
        pygame.draw.rect(win, RED, pygame.Rect(meta[0] * CELL_SIZE, meta[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE))
        
        # 4. Barra de Herramientas Principal
        pygame.draw.rect(win, UI_BG, (0, ROWS * CELL_SIZE, WIDTH, UI_HEIGHT))
        
        color_inicio = BTN_ACTIVE if modo_actual == 'inicio' else BTN_NORMAL
        color_meta = BTN_ACTIVE if modo_actual == 'meta' else BTN_NORMAL
        
        # Botones Fila 1
        pygame.draw.rect(win, BTN_NORMAL, btn_reiniciar, border_radius=5)
        pygame.draw.rect(win, color_inicio, btn_inicio, border_radius=5)
        pygame.draw.rect(win, color_meta, btn_meta, border_radius=5)
        
        draw_text(win, "Reiniciar Mapa", font, WHITE, btn_reiniciar)
        draw_text(win, "Elegir Inicio (Verde)", font, BLACK if modo_actual == 'inicio' else WHITE, btn_inicio)
        draw_text(win, "Elegir Meta (Rojo)", font, BLACK if modo_actual == 'meta' else WHITE, btn_meta)
        
        # Botones Fila 2
        pygame.draw.rect(win, BTN_NORMAL, btn_dif_main, border_radius=5)
        pygame.draw.rect(win, BTN_ACTION, btn_generar, border_radius=5)
        
        draw_text(win, f"{dificultad}  ▼", font, WHITE, btn_dif_main)
        draw_text(win, "GENERAR OBSTÁCULOS", font, WHITE, btn_generar)
        
        # Dibujar Toggle Switch (Texto + Switch)
        draw_text(win, "Metas Aleatorias:", font, WHITE, rect_toggle_area, align="left")
        draw_toggle_switch(win, rect_toggle_switch, power_on)

        # 5. RENDERIZAR LISTA DESPLEGABLE (Encima de todo lo demás)
        dropdown_rects = []
        if dropdown_open:
            for i, opc in enumerate(lista_dificultades):
                # Despliega las opciones hacia arriba para que no se corten
                rect_opc = pygame.Rect(btn_dif_main.x, btn_dif_main.y - (35 * (3 - i)), btn_dif_main.width, 35)
                dropdown_rects.append((rect_opc, opc))
                pygame.draw.rect(win, (60, 60, 60), rect_opc)
                pygame.draw.rect(win, WHITE, rect_opc, 1) # Borde blanco
                draw_text(win, opc, font, WHITE, rect_opc)
        
        pygame.display.update()

        # --- EVENTOS ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = pygame.mouse.get_pos()
                
                # Lógica del Dropdown (Si está abierto, prioriza detectar clics en él)
                if dropdown_open:
                    opcion_seleccionada = False
                    for rect, opc in dropdown_rects:
                        if rect.collidepoint(pos):
                            dificultad = opc
                            dropdown_open = False
                            opcion_seleccionada = True
                            break
                    if opcion_seleccionada:
                        continue # Salta al siguiente frame
                    else:
                        dropdown_open = False # Cierra si hizo clic fuera de la lista
                
                # Clics en los demás elementos de la UI
                if pos[1] > ROWS * CELL_SIZE:
                    if btn_reiniciar.collidepoint(pos):
                        malla.limpiar_muros()
                        camino = calcular_ruta_astar(malla, inicio, meta)
                        modo_actual = 'muros'
                    elif btn_inicio.collidepoint(pos):
                        modo_actual = 'inicio' if modo_actual != 'inicio' else 'muros'
                    elif btn_meta.collidepoint(pos):
                        modo_actual = 'meta' if modo_actual != 'meta' else 'muros'
                    elif btn_dif_main.collidepoint(pos):
                        dropdown_open = True
                    elif rect_toggle_switch.collidepoint(pos):
                        power_on = not power_on 
                    elif btn_generar.collidepoint(pos):
                        inicio, meta, camino = generar_escenario_valido(malla, inicio, meta, dificultad, power_on)

            # Clics sostenidos en la grilla (Solo si el dropdown está cerrado)
            botones_mouse = pygame.mouse.get_pressed()
            pos = pygame.mouse.get_pos()
            
            if pos[1] < ROWS * CELL_SIZE and not dropdown_open:
                x, y = pos[0] // CELL_SIZE, pos[1] // CELL_SIZE
                if 0 <= x < COLS and 0 <= y < ROWS:
                    if botones_mouse[0]: 
                        if modo_actual == 'muros':
                            if (x, y) != inicio and (x, y) != meta and malla.graph[(x, y)]: 
                                malla.agregar_obstaculo(x, y)
                                camino = calcular_ruta_astar(malla, inicio, meta)
                        elif modo_actual == 'inicio':
                            if (x, y) != meta and malla.graph[(x, y)]:
                                inicio = (x, y)
                                camino = calcular_ruta_astar(malla, inicio, meta)
                                modo_actual = 'muros'
                        elif modo_actual == 'meta':
                            if (x, y) != inicio and malla.graph[(x, y)]:
                                meta = (x, y)
                                camino = calcular_ruta_astar(malla, inicio, meta)
                                modo_actual = 'muros'
                                
                    elif botones_mouse[2]:
                        if modo_actual == 'muros' and not malla.graph[(x, y)]: 
                            malla.quitar_obstaculo(x, y)
                            camino = calcular_ruta_astar(malla, inicio, meta)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()