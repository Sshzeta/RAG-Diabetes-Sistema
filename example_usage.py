"""
Script de Ejemplo - Uso del Sistema RAG de Diabetes
====================================================

Este script muestra cómo usar el sistema RAG programáticamente
sin necesidad del servidor LangServe.

Uso:
    python example_usage.py
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.rag.rag_system import create_rag_system


def example_basic_query():
    """Ejemplo básico de consulta"""

    print("\n" + "="*80)
    print("EJEMPLO 1: CONSULTA BÁSICA")
    print("="*80)

    # Crear sistema RAG
    print("\n📦 Inicializando sistema RAG...")
    rag = create_rag_system()

    # Hacer consulta
    question = "¿Cuál es la diferencia entre diabetes tipo 1 y tipo 2?"
    print(f"\n❓ Pregunta: {question}")

    answer = rag.query(question)
    print(f"\n💬 Respuesta:\n{answer}")


def example_detailed_query():
    """Ejemplo con detalles de la consulta"""

    print("\n" + "="*80)
    print("EJEMPLO 2: CONSULTA CON DETALLES")
    print("="*80)

    rag = create_rag_system()

    question = "¿Qué son los agonistas de GLP-1?"
    print(f"\n❓ Pregunta: {question}")

    result = rag.query_with_details(question)

    print(f"\n📊 Detalles de la respuesta:")
    print(f"  - Contexto encontrado: {result['context_found']}")
    print(f"  - Número de fuentes: {result['num_sources']}")

    if result['sources']:
        print(f"\n📚 Fuentes consultadas:")
        for src in result['sources']:
            print(f"  - {src['source']} (chunk {src['chunk_index']})")

    print(f"\n💬 Respuesta:\n{result['answer']}")


def example_out_of_scope_query():
    """Ejemplo de pregunta fuera de alcance"""

    print("\n" + "="*80)
    print("EJEMPLO 3: PREGUNTA FUERA DE ALCANCE")
    print("="*80)

    rag = create_rag_system()

    question = "¿Cómo se trata la artritis reumatoide?"
    print(f"\n❓ Pregunta: {question}")
    print("  (Esta pregunta NO está relacionada con diabetes)")

    result = rag.query_with_details(question)

    print(f"\n📊 Detalles:")
    print(f"  - Contexto encontrado: {result['context_found']}")
    print(f"  - Número de fuentes: {result['num_sources']}")

    print(f"\n💬 Respuesta:\n{result['answer']}")
    print("\n✅ El sistema correctamente indica que no tiene información.")


def example_multiple_queries():
    """Ejemplo de múltiples consultas"""

    print("\n" + "="*80)
    print("EJEMPLO 4: MÚLTIPLES CONSULTAS")
    print("="*80)

    rag = create_rag_system()

    questions = [
        "¿Qué es la HbA1c?",
        "¿Cuál es el objetivo de HbA1c?",
        "¿Qué es la cetoacidosis diabética?",
    ]

    print(f"\n🔄 Procesando {len(questions)} preguntas...")

    for i, question in enumerate(questions, 1):
        print(f"\n[{i}/{len(questions)}] {question}")
        answer = rag.query(question)
        print(f"    → {answer[:150]}..." if len(answer) > 150 else f"    → {answer}")


def interactive_mode():
    """Modo interactivo"""

    print("\n" + "="*80)
    print("MODO INTERACTIVO")
    print("="*80)
    print("\nEscribe tus preguntas sobre diabetes.")
    print("Escribe 'salir' para terminar.\n")

    rag = create_rag_system()

    while True:
        try:
            question = input("\n❓ Tu pregunta: ").strip()

            if not question:
                continue

            if question.lower() in ['salir', 'exit', 'quit', 'q']:
                print("\n👋 ¡Hasta luego!")
                break

            print("\n🤔 Procesando...")
            answer = rag.query(question)
            print(f"\n💬 Respuesta:\n{answer}\n")

        except KeyboardInterrupt:
            print("\n\n👋 ¡Hasta luego!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")


def main():
    """Función principal"""

    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║          EJEMPLOS DE USO - SISTEMA RAG DIABETES                              ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝

Selecciona un ejemplo para ejecutar:

  1. Consulta básica
  2. Consulta con detalles
  3. Pregunta fuera de alcance
  4. Múltiples consultas
  5. Modo interactivo
  0. Salir

    """)

    while True:
        try:
            choice = input("Selecciona una opción (0-5): ").strip()

            if choice == "1":
                example_basic_query()
            elif choice == "2":
                example_detailed_query()
            elif choice == "3":
                example_out_of_scope_query()
            elif choice == "4":
                example_multiple_queries()
            elif choice == "5":
                interactive_mode()
            elif choice == "0":
                print("\n👋 ¡Hasta luego!")
                break
            else:
                print("\n⚠️  Opción inválida. Intenta de nuevo.")

            # Preguntar si quiere continuar
            if choice in ["1", "2", "3", "4"]:
                cont = input("\n¿Ejecutar otro ejemplo? (s/n): ").strip().lower()
                if cont != 's':
                    print("\n👋 ¡Hasta luego!")
                    break

        except KeyboardInterrupt:
            print("\n\n👋 ¡Hasta luego!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    main()
