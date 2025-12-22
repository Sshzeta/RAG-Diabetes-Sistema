"""
Sistema de Evaluación del RAG
==============================

Evalúa el rendimiento del sistema RAG usando los datasets de preguntas
respondibles y no respondibles.

Métricas:
- Accuracy: % de preguntas correctamente manejadas
- Precisión: % de respuestas válidas que son correctas
- Recall: % de preguntas respondibles que reciben respuesta
- F1-Score: Media armónica de precisión y recall
"""

import sys
import os
from pathlib import Path

# Fix Windows encoding issues
if os.name == 'nt':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from typing import Dict, List
import pandas as pd
from tqdm import tqdm

from src.rag.rag_system import create_rag_system
from src.evaluation.evaluation_datasets import (
    get_answerable_questions,
    get_non_answerable_questions
)


class RAGEvaluator:
    """Evaluador del sistema RAG"""

    def __init__(self, rag_system):
        self.rag_system = rag_system
        self.results = []

    def evaluate_question(self, question_data: Dict, expected_answerable: bool) -> Dict:
        """
        Evalúa una pregunta individual

        Args:
            question_data: Dict con pregunta y metadata
            expected_answerable: True si debería responder, False si debería rechazar

        Returns:
            Dict con resultados de evaluación
        """
        question = question_data["question"]

        # Obtener respuesta del sistema
        response_data = self.rag_system.query_with_details(question)
        answer = response_data["answer"]

        # Detectar si el sistema rechazó la pregunta
        rejected = "No tengo información suficiente" in answer

        # Evaluar corrección
        if expected_answerable:
            # Debería responder
            correct = not rejected and len(answer) > 50  # Respuesta sustancial
            result_type = "True Positive" if correct else "False Negative"
        else:
            # Debería rechazar
            correct = rejected
            result_type = "True Negative" if correct else "False Positive"

        return {
            "question_id": question_data["id"],
            "question": question,
            "category": question_data.get("category", "N/A"),
            "expected_answerable": expected_answerable,
            "answer": answer,
            "rejected": rejected,
            "correct": correct,
            "result_type": result_type,
            "num_sources": response_data.get("num_sources", 0),
            "context_found": response_data.get("context_found", False)
        }

    def run_evaluation(self) -> pd.DataFrame:
        """
        Ejecuta evaluación completa

        Returns:
            DataFrame con resultados detallados
        """
        print("\n" + "="*80)
        print("INICIANDO EVALUACIÓN DEL SISTEMA RAG")
        print("="*80)

        # Obtener datasets
        answerable = get_answerable_questions()
        non_answerable = get_non_answerable_questions()

        total_questions = len(answerable) + len(non_answerable)

        print(f"\n📊 Configuración de evaluación:")
        print(f"   - Preguntas respondibles: {len(answerable)}")
        print(f"   - Preguntas no respondibles: {len(non_answerable)}")
        print(f"   - Total: {total_questions}")

        # Evaluar preguntas respondibles
        print(f"\n✅ Evaluando preguntas RESPONDIBLES...")
        for q_data in tqdm(answerable, desc="Respondibles"):
            result = self.evaluate_question(q_data, expected_answerable=True)
            self.results.append(result)

        # Evaluar preguntas no respondibles
        print(f"\n❌ Evaluando preguntas NO RESPONDIBLES...")
        for q_data in tqdm(non_answerable, desc="No respondibles"):
            result = self.evaluate_question(q_data, expected_answerable=False)
            self.results.append(result)

        # Crear DataFrame
        df = pd.DataFrame(self.results)

        return df

    def calculate_metrics(self, df: pd.DataFrame) -> Dict:
        """
        Calcula métricas de evaluación

        Returns:
            Dict con métricas calculadas
        """
        # Contadores
        total = len(df)
        correct = df["correct"].sum()

        # Métricas por tipo
        tp = len(df[df["result_type"] == "True Positive"])    # Respondió correctamente
        tn = len(df[df["result_type"] == "True Negative"])    # Rechazó correctamente
        fp = len(df[df["result_type"] == "False Positive"])   # Respondió cuando no debía
        fn = len(df[df["result_type"] == "False Negative"])   # Rechazó cuando debía responder

        # Métricas globales
        accuracy = correct / total if total > 0 else 0

        # Precisión: De las que respondió, cuántas eran correctas
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0

        # Recall: De las que debía responder, cuántas respondió
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0

        # F1-Score
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

        # Specificity: De las que debía rechazar, cuántas rechazó
        specificity = tn / (tn + fp) if (tn + fp) > 0 else 0

        return {
            "total_questions": total,
            "correct": correct,
            "accuracy": accuracy,
            "true_positives": tp,
            "true_negatives": tn,
            "false_positives": fp,
            "false_negatives": fn,
            "precision": precision,
            "recall": recall,
            "f1_score": f1,
            "specificity": specificity
        }

    def print_results(self, df: pd.DataFrame, metrics: Dict):
        """Imprime resultados de evaluación"""

        print("\n" + "="*80)
        print("RESULTADOS DE EVALUACIÓN")
        print("="*80)

        print(f"\n📈 MÉTRICAS GLOBALES:")
        print("-" * 80)
        print(f"  Accuracy:        {metrics['accuracy']:.2%} ({metrics['correct']}/{metrics['total_questions']})")
        print(f"  Precision:       {metrics['precision']:.2%}")
        print(f"  Recall:          {metrics['recall']:.2%}")
        print(f"  F1-Score:        {metrics['f1_score']:.2%}")
        print(f"  Specificity:     {metrics['specificity']:.2%}")

        print(f"\n📊 MATRIZ DE CONFUSIÓN:")
        print("-" * 80)
        print(f"  True Positives (TP):   {metrics['true_positives']:2d}  (Respondió correctamente)")
        print(f"  True Negatives (TN):   {metrics['true_negatives']:2d}  (Rechazó correctamente)")
        print(f"  False Positives (FP):  {metrics['false_positives']:2d}  (Respondió cuando no debía)")
        print(f"  False Negatives (FN):  {metrics['false_negatives']:2d}  (Rechazó cuando debía responder)")

        # Análisis por categoría
        print(f"\n📋 RENDIMIENTO POR CATEGORÍA:")
        print("-" * 80)

        category_stats = df.groupby("category")["correct"].agg(["sum", "count"])
        category_stats["accuracy"] = category_stats["sum"] / category_stats["count"]

        for category, row in category_stats.iterrows():
            print(f"  {category:30s}: {row['accuracy']:.1%} ({int(row['sum'])}/{int(row['count'])})")

        # Errores
        errors = df[~df["correct"]]
        if len(errors) > 0:
            print(f"\n⚠️  ERRORES DETECTADOS ({len(errors)}):")
            print("-" * 80)
            for _, error in errors.iterrows():
                print(f"\n  ID: {error['question_id']}")
                print(f"  Pregunta: {error['question']}")
                print(f"  Categoría: {error['category']}")
                print(f"  Tipo de error: {error['result_type']}")
                print(f"  Respuesta: {error['answer'][:150]}...")

        print("\n" + "="*80)

    def save_results(self, df: pd.DataFrame, output_path: str = "data/processed/evaluation_results.csv"):
        """Guarda resultados en CSV"""
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False, encoding='utf-8')
        print(f"\n💾 Resultados guardados en: {output_path}")


def main():
    """Función principal de evaluación"""

    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║          EVALUACIÓN DEL SISTEMA RAG - DIABETES                               ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """)

    # Crear sistema RAG
    print("\n🚀 Inicializando sistema RAG...")
    rag_system = create_rag_system()

    # Crear evaluador
    evaluator = RAGEvaluator(rag_system)

    # Ejecutar evaluación
    results_df = evaluator.run_evaluation()

    # Calcular métricas
    metrics = evaluator.calculate_metrics(results_df)

    # Mostrar resultados
    evaluator.print_results(results_df, metrics)

    # Guardar resultados
    evaluator.save_results(results_df)

    print("""
✅ Evaluación completada exitosamente

Próximos pasos:
  → Revisar errores y ajustar sistema si es necesario
  → Desplegar en LangServe para acceso vía API
    """)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Evaluación interrumpida por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error durante evaluación: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
