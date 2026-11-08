# main.py
import time
from navmesh import NavMesh
from astar import calcular_ruta_astar

def main():
    print("--- Fase 1: Generación de NavMesh ---")
    malla = NavMesh(40, 40)
    print(f"✅ Malla generada con éxito ({len(malla.graph)} nodos).")
    
    print("\n--- Fase 2: Prueba del Motor A* ---")
    inicio = (0, 0)
    meta = (39, 39)
    
    print(f"Buscando ruta óptima desde {inicio} hasta {meta}...")
    
    # Medimos el tiempo de ejecución para tu justificación de rendimiento (ABET 4)
    start_time = time.time()
    camino = calcular_ruta_astar(malla, inicio, meta)
    end_time = time.time()
    
    if camino:
        print(f"✅ Ruta encontrada en {(end_time - start_time):.5f} segundos.")
        print(f"✅ Nodos recorridos: {len(camino)}")
        print("Primeros 5 pasos:", camino[:5])
        print("Últimos 5 pasos:", camino[-5:])
    else:
        print("❌ No se encontró una ruta posible.")

if __name__ == "__main__":
    main()