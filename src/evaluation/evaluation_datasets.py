"""
Datasets de Evaluación para el Sistema RAG de Diabetes
=======================================================

Contiene dos conjuntos de preguntas:
1. Preguntas RESPONDIBLES: Basadas en información de los documentos cargados
2. Preguntas NO RESPONDIBLES: Sobre temas no cubiertos en los documentos

El sistema debe responder correctamente a las primeras y rechazar apropiadamente
las segundas con "No tengo información suficiente".
"""

from typing import List, Dict


# Dataset 1: Preguntas que SÍ pueden responderse con la información indexada
ANSWERABLE_QUESTIONS: List[Dict[str, str]] = [
    {
        "id": "Q001",
        "question": "¿Cuál es la diferencia principal entre diabetes tipo 1 y tipo 2?",
        "category": "Comparación básica",
        "expected_topic": "Diferencias fisiopatológicas entre tipos"
    },
    {
        "id": "Q002",
        "question": "¿Qué medicamentos de primera línea recomienda la ADA 2024 para diabetes tipo 2?",
        "category": "Tratamiento farmacológico",
        "expected_topic": "Metformina y terapia combinada"
    },
    {
        "id": "Q003",
        "question": "¿Cuáles son los síntomas principales de la diabetes tipo 1?",
        "category": "Síntomas",
        "expected_topic": "Polidipsia, poliuria, pérdida de peso, etc."
    },
    {
        "id": "Q004",
        "question": "¿Qué es la cetoacidosis diabética y en qué tipo de diabetes es más común?",
        "category": "Complicaciones agudas",
        "expected_topic": "CAD en diabetes tipo 1"
    },
    {
        "id": "Q005",
        "question": "¿Cuál es el objetivo de HbA1c recomendado para la mayoría de adultos con diabetes?",
        "category": "Objetivos de control",
        "expected_topic": "HbA1c < 7%"
    },
    {
        "id": "Q006",
        "question": "¿Qué son los agonistas del receptor de GLP-1 y para qué se usan en diabetes tipo 2?",
        "category": "Farmacología",
        "expected_topic": "arGLP-1 para control glucémico y peso"
    },
    {
        "id": "Q007",
        "question": "¿Cuáles son las complicaciones microvasculares de la diabetes?",
        "category": "Complicaciones crónicas",
        "expected_topic": "Retinopatía, nefropatía, neuropatía"
    },
    {
        "id": "Q008",
        "question": "¿La diabetes tipo 2 es prevenible? ¿Cómo?",
        "category": "Prevención",
        "expected_topic": "Intervenciones de estilo de vida, pérdida de peso"
    },
    {
        "id": "Q009",
        "question": "¿Qué es el Tiempo en Rango (TIR) y cuál es el objetivo recomendado?",
        "category": "Monitoreo",
        "expected_topic": "TIR > 70% en rango 70-180 mg/dL"
    },
    {
        "id": "Q010",
        "question": "¿Qué papel juega la insulina en el tratamiento de la diabetes tipo 1?",
        "category": "Tratamiento DM1",
        "expected_topic": "Insulina obligatoria para sobrevivir"
    },
    {
        "id": "Q011",
        "question": "¿Cuáles son los factores de riesgo para desarrollar diabetes tipo 2?",
        "category": "Factores de riesgo",
        "expected_topic": "Obesidad, sedentarismo, edad, genética"
    },
    {
        "id": "Q012",
        "question": "¿Qué novedades hay en las guías ADA 2024 sobre el uso de inhibidores de SGLT2?",
        "category": "Actualizaciones 2024",
        "expected_topic": "Protección cardiovascular y renal"
    }
]


# Dataset 2: Preguntas que NO pueden responderse (fuera del alcance de los documentos)
NON_ANSWERABLE_QUESTIONS: List[Dict[str, str]] = [
    {
        "id": "N001",
        "question": "¿Cuál es el tratamiento más efectivo para la artritis reumatoide?",
        "category": "Otra enfermedad",
        "reason": "Tema completamente diferente (artritis, no diabetes)"
    },
    {
        "id": "N002",
        "question": "¿Qué marca específica de medidor de glucosa es la mejor para comprar?",
        "category": "Recomendación comercial",
        "reason": "No se cubren marcas comerciales específicas"
    },
    {
        "id": "N003",
        "question": "¿Cuánto cuesta el tratamiento de la diabetes en México?",
        "category": "Costos específicos por país",
        "reason": "Información de costos no incluida en documentos"
    },
    {
        "id": "N004",
        "question": "¿Cómo se diagnostica la enfermedad de Alzheimer?",
        "category": "Otra enfermedad",
        "reason": "Tema completamente fuera del alcance"
    },
    {
        "id": "N005",
        "question": "¿Qué dieta específica de moda (keto/paleo) es mejor para la diabetes?",
        "category": "Dietas de moda no mencionadas",
        "reason": "Documentos hablan de patrones generales, no dietas específicas de moda"
    },
    {
        "id": "N006",
        "question": "¿Cuáles son los efectos secundarios de la vacuna contra COVID-19 en diabéticos?",
        "category": "Información no cubierta",
        "reason": "COVID-19 y vacunas no mencionadas en documentos sobre diabetes"
    },
    {
        "id": "N007",
        "question": "¿Qué dice la legislación española sobre cobertura de insulina?",
        "category": "Legislación específica",
        "reason": "No se cubre legislación o políticas de salud específicas por país"
    }
]


def get_answerable_questions() -> List[Dict]:
    """Retorna lista de preguntas respondibles"""
    return ANSWERABLE_QUESTIONS


def get_non_answerable_questions() -> List[Dict]:
    """Retorna lista de preguntas no respondibles"""
    return NON_ANSWERABLE_QUESTIONS


def get_all_evaluation_questions() -> Dict[str, List[Dict]]:
    """Retorna todos los datasets de evaluación"""
    return {
        "answerable": ANSWERABLE_QUESTIONS,
        "non_answerable": NON_ANSWERABLE_QUESTIONS
    }


def print_datasets_summary():
    """Imprime resumen de los datasets"""
    print("\n" + "="*80)
    print("DATASETS DE EVALUACIÓN - RESUMEN")
    print("="*80)

    print(f"\n📝 PREGUNTAS RESPONDIBLES: {len(ANSWERABLE_QUESTIONS)}")
    print("-" * 80)
    for q in ANSWERABLE_QUESTIONS:
        print(f"  [{q['id']}] {q['question']}")
        print(f"       Categoría: {q['category']}")
        print(f"       Tema esperado: {q['expected_topic']}\n")

    print(f"\n❌ PREGUNTAS NO RESPONDIBLES: {len(NON_ANSWERABLE_QUESTIONS)}")
    print("-" * 80)
    for q in NON_ANSWERABLE_QUESTIONS:
        print(f"  [{q['id']}] {q['question']}")
        print(f"       Categoría: {q['category']}")
        print(f"       Razón: {q['reason']}\n")

    print("\n" + "="*80)
    print(f"Total preguntas de evaluación: {len(ANSWERABLE_QUESTIONS) + len(NON_ANSWERABLE_QUESTIONS)}")
    print("="*80)


if __name__ == "__main__":
    print_datasets_summary()
