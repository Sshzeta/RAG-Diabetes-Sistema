"""Script para probar el sistema RAG mediante la API"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_query(question):
    """Prueba una consulta al sistema RAG"""
    print(f"\n{'='*80}")
    print(f"PREGUNTA: {question}")
    print('='*80)

    try:
        # El schema ahora solo requiere "question"
        response = requests.post(
            f"{BASE_URL}/diabetes-rag/invoke",
            json={"input": {"question": question}},
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()
            answer = result.get("output", {}).get("answer", "No hay respuesta")
            print(f"\nRESPUESTA:\n{answer}\n")
        else:
            print(f"[ERROR] Status code: {response.status_code}")
            print(f"Response: {response.text}")

    except requests.exceptions.ConnectionError:
        print("[ERROR] No se puede conectar al servidor. Asegurate de que este corriendo.")
    except Exception as e:
        print(f"[ERROR] {e}")


if __name__ == "__main__":
    print("\n" + "="*80)
    print(" PRUEBAS DEL SISTEMA RAG - DIABETES")
    print("="*80)

    # Prueba 1: Pregunta sobre diferencias
    test_query("Cual es la diferencia principal entre diabetes tipo 1 y tipo 2?")

    # Prueba 2: Pregunta sobre tratamiento
    test_query("Que medicamentos se usan para tratar la diabetes tipo 2?")

    # Prueba 3: Pregunta fuera de alcance
    test_query("Cual es el tratamiento para la artritis reumatoide?")

    print("\n" + "="*80)
    print(" PRUEBAS COMPLETADAS")
    print("="*80)
    print(f"\nPlayground interactivo disponible en: {BASE_URL}/diabetes-rag/playground")
    print(f"Documentacion API disponible en: {BASE_URL}/docs")
