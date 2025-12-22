"""Demostracion completa del sistema RAG"""

import requests
import json

BASE_URL = "http://localhost:8000"

def hacer_pregunta(pregunta, titulo):
    """Hace una pregunta al sistema RAG y muestra la respuesta"""
    print(f"\n{'='*80}")
    print(f"{titulo}")
    print(f"PREGUNTA: {pregunta}")
    print('='*80)

    try:
        # El schema ahora solo requiere "question"
        response = requests.post(
            f"{BASE_URL}/diabetes-rag/invoke",
            json={"input": {"question": pregunta}},
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()
            answer = result.get("output", {}).get("answer", "No hay respuesta")
            print(f"\nRESPUESTA:\n{answer}\n")
        else:
            print(f"[ERROR] Status: {response.status_code}")

    except Exception as e:
        print(f"[ERROR] {e}")


if __name__ == "__main__":
    print("\n" + "="*80)
    print(" DEMOSTRACION COMPLETA DEL SISTEMA RAG - DIABETES")
    print("="*80)

    # 1. Pregunta sobre diferencias fundamentales
    hacer_pregunta(
        "Cual es la diferencia principal entre diabetes tipo 1 y tipo 2?",
        "TEST 1: DIFERENCIAS FUNDAMENTALES"
    )

    # 2. Pregunta sobre sintomas especificos
    hacer_pregunta(
        "Cuales son los sintomas principales de la diabetes tipo 1?",
        "TEST 2: SINTOMAS ESPECIFICOS"
    )

    # 3. Pregunta sobre tratamiento
    hacer_pregunta(
        "Que medicamentos de primera linea recomienda la ADA 2024 para diabetes tipo 2?",
        "TEST 3: TRATAMIENTO SEGUN GUIAS 2024"
    )

    # 4. Pregunta sobre complicaciones
    hacer_pregunta(
        "Cuales son las complicaciones microvasculares de la diabetes?",
        "TEST 4: COMPLICACIONES"
    )

    # 5. Pregunta sobre objetivos clinicos
    hacer_pregunta(
        "Cual es el objetivo de HbA1c recomendado para adultos con diabetes?",
        "TEST 5: OBJETIVOS CLINICOS"
    )

    # 6. Pregunta sobre cetoacidosis
    hacer_pregunta(
        "Que es la cetoacidosis diabetica y en que tipo de diabetes es mas comun?",
        "TEST 6: EMERGENCIAS DIABETICAS"
    )

    # 7. Pregunta fuera de alcance - otra enfermedad
    hacer_pregunta(
        "Como se trata la hipertension arterial?",
        "TEST 7: FUERA DE ALCANCE - OTRA ENFERMEDAD"
    )

    # 8. Pregunta fuera de alcance - recomendacion comercial
    hacer_pregunta(
        "Que marca de medidor de glucosa es la mejor?",
        "TEST 8: FUERA DE ALCANCE - RECOMENDACION COMERCIAL"
    )

    print("\n" + "="*80)
    print(" DEMOSTRACION COMPLETADA")
    print("="*80)
    print(f"\nAccede al playground en: {BASE_URL}/diabetes-rag/playground")
    print(f"Documentacion en: {BASE_URL}/docs")
    print(f"Estado del sistema en: {BASE_URL}/system-info")
