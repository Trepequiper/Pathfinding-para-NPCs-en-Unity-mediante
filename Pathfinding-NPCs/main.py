# main.py
import time
from navmesh import NavMesh
from astar import calcular_ruta_astar

def main():
    malla = NavMesh(40, 40)
    inicio = (0, 0)
    meta = (39, 39)
    
    print("--- Fase 1 y 2: Ruta original ---")
    camino_original = calcular_ruta_astar(malla, inicio, meta)
    print(f"✅ Ruta original en línea recta: {len(camino_original)} pasos.")
    
    print("\n--- Fase 3: Entorno Dinámico (Obstáculos en tiempo real) ---")
    print("⚠️ ¡Alerta! Un obstáculo dinámico acaba de bloquear el centro del mapa...")
    
    # Creamos una "pared" en el medio de la diagonal original (del nodo 15 al 25)
    for i in range(15, 26):
        malla.agregar_obstaculo(i, i)       # Bloquea la diagonal
        malla.agregar_obstaculo(i, i+1)     # Engrosa el muro
        malla.agregar_obstaculo(i+1, i)     # Engrosa el muro
        
    print("🔄 Recalculando nueva ruta óptima...")
    
    start_time = time.time()
    camino_nuevo = calcular_ruta_astar(malla, inicio, meta)
    end_time = time.time()
    
    if camino_nuevo:
        print(f"✅ ¡Ruta recalculada con éxito! (Tiempo: {(end_time - start_time):.5f} seg)")
        print(f"✅ Nuevos nodos recorridos: {len(camino_nuevo)} (tuvo que dar un rodeo)")
        print("\nComparativa en el tramo bloqueado (pasos 15 al 20):")
        print(f"Original: {camino_original[15:20]}")
        print(f"Nueva   : {camino_nuevo[15:20]} <- ¡Mira cómo cambia las coordenadas para evadir!")
    else:
        print("❌ No hay ruta posible, el NPC está atrapado.")

if __name__ == "__main__":
    main()