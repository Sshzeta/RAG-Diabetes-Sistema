"""
Servidor LangServe - Sistema RAG Diabetes
==========================================

Despliega el sistema RAG como API REST con playground interactivo.

Endpoints:
- POST /diabetes-rag/invoke - Consulta única
- POST /diabetes-rag/batch - Consultas en lote
- POST /diabetes-rag/stream - Respuesta streaming
- GET /diabetes-rag/playground - Interfaz web interactiva

Uso:
    python server.py

Luego abrir: http://localhost:8000/diabetes-rag/playground
"""

import sys
import os
from pathlib import Path

# Fix Windows encoding issues
if os.name == 'nt':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

sys.path.insert(0, str(Path(__file__).parent))

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse, JSONResponse, HTMLResponse
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from langserve import add_routes
from langchain_core.runnables import RunnableLambda
from langchain_core.messages import HumanMessage
from pydantic import BaseModel, Field, ValidationError

from src.rag.rag_system import create_rag_system
from config.settings import settings

# Crear aplicación FastAPI
app = FastAPI(
    title="Sistema RAG - Diabetes Tipos 1 y 2",
    version="1.0.0",
    description="""
    Sistema de Recuperación y Generación Aumentada (RAG) especializado en diabetes.

    **Características:**
    - Consulta documentos médicos sobre diabetes tipos 1 y 2
    - Respuestas basadas en guías clínicas actualizadas (ADA 2024, SEMERGEN)
    - Detección inteligente de preguntas fuera de alcance
    - Citas de fuentes para transparencia

    **Stack Tecnológico:**
    - LangChain + LangGraph para orchestración
    - Qdrant Cloud para vector storage
    - OpenAI para embeddings (text-embedding-3-small) y LLM (gpt-4o-mini)
    - LangServe para API REST

    **Uso del Playground:**
    1. Ingresa tu pregunta sobre diabetes
    2. El sistema recupera contexto relevante
    3. Genera respuesta basada solo en documentos indexados
    4. Si no tiene información suficiente, lo indica claramente

    **Ejemplos de preguntas:**
    - "¿Cuál es la diferencia entre diabetes tipo 1 y tipo 2?"
    - "¿Qué medicamentos recomienda la ADA 2024 para diabetes tipo 2?"
    - "¿Cuáles son las complicaciones de la diabetes?"
    - "¿Qué es el Tiempo en Rango (TIR)?"
    """,
)


# Manejador personalizado de errores de validación
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Personaliza los mensajes de error de validación para hacerlos más amigables
    """
    errors = exc.errors()

    # Si el error es por campo faltante 'question'
    for error in errors:
        if error.get('type') == 'missing' and 'question' in str(error.get('loc', '')):
            return JSONResponse(
                status_code=422,
                content={
                    "detail": [{
                        "loc": ["body", "input", "question"],
                        "msg": "Ingresa tu pregunta sobre diabetes tipo 1 o tipo 2",
                        "type": "value_error"
                    }]
                }
            )

    # Para otros errores, devolver el mensaje original
    return JSONResponse(
        status_code=422,
        content={"detail": errors}
    )


# Definir schemas de input/output
class RAGInput(BaseModel):
    """Ingresa tu pregunta"""
    question: str = Field(
        default="",
        title="Pregunta",
        description="Ingresa tu pregunta sobre diabetes",
        examples=["¿Cuál es la diferencia entre diabetes tipo 1 y tipo 2?"]
    )

    class Config:
        json_schema_extra = {
            "title": "Pregunta",
            "description": "Ingresa tu pregunta sobre diabetes"
        }


class RAGOutput(BaseModel):
    """Respuesta del sistema"""
    answer: str = Field(title="Respuesta", description="Respuesta del sistema")
    question: str = Field(title="Pregunta", description="Tu pregunta")


# Inicializar sistema RAG
print("🚀 Inicializando Sistema RAG...")
rag_system = create_rag_system()
print("✅ Sistema RAG listo")


# Wrapper para LangServe
def rag_query_wrapper(input_data):
    """
    Wrapper para compatibilidad con LangServe

    Args:
        input_data: Dict o RAGInput con la pregunta del usuario

    Returns:
        Dict con la respuesta y la pregunta original
    """
    # Manejar tanto dict como objeto Pydantic
    if isinstance(input_data, dict):
        question = input_data.get("question", "")
    else:
        question = input_data.question

    # Obtener respuesta del sistema RAG
    answer = rag_system.query(question)

    return {"answer": answer, "question": question}


# Crear runnable con schemas tipados
rag_runnable = RunnableLambda(rag_query_wrapper).with_types(
    input_type=RAGInput,
    output_type=RAGOutput
)


# Añadir rutas de LangServe
add_routes(
    app,
    rag_runnable,
    path="/diabetes-rag",
    enabled_endpoints=["invoke", "batch", "stream", "stream_log", "playground"],
    playground_type="default"
)


# Endpoint raíz - interfaz personalizada
@app.get("/", response_class=HTMLResponse)
async def home():
    """Interfaz web personalizada en español"""
    html_path = Path(__file__).parent / "templates" / "index.html"
    with open(html_path, 'r', encoding='utf-8') as f:
        return f.read()


@app.get("/playground-original")
async def redirect_to_playground():
    """Redirige al playground original de LangServe"""
    return RedirectResponse(url="/diabetes-rag/playground")


# Endpoint de salud
@app.get("/health")
async def health_check():
    """Endpoint de health check"""
    return {
        "status": "healthy",
        "service": "Diabetes RAG System",
        "version": "1.0.0",
        "qdrant_collection": settings.qdrant_collection_name,
        "embedding_model": settings.embedding_model,
        "llm_model": settings.llm_model
    }


# Endpoint de información del sistema
@app.get("/system-info")
async def system_info():
    """Información del sistema RAG"""
    return {
        "name": "Sistema RAG - Diabetes",
        "version": "1.0.0",
        "description": "Sistema especializado en consultas sobre diabetes tipos 1 y 2",
        "configuration": {
            "vector_store": "Qdrant Cloud",
            "collection": settings.qdrant_collection_name,
            "embedding_model": settings.embedding_model,
            "embedding_dimensions": settings.embedding_dimensions,
            "llm_model": settings.llm_model,
            "llm_temperature": settings.llm_temperature,
            "retriever_top_k": settings.retriever_top_k,
            "retriever_score_threshold": settings.retriever_score_threshold
        },
        "data_sources": [
            "Diabetes Tipo 1 - Guía Médica Completa (2024)",
            "Diabetes Tipo 2 - Guía Clínica ADA 2024 y SEMERGEN",
            "Comparación entre Diabetes Tipo 1 y Tipo 2"
        ],
        "endpoints": {
            "invoke": "/diabetes-rag/invoke",
            "batch": "/diabetes-rag/batch",
            "stream": "/diabetes-rag/stream",
            "playground": "/diabetes-rag/playground"
        }
    }


if __name__ == "__main__":
    import uvicorn

    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║          SERVIDOR LANGSERVE - SISTEMA RAG DIABETES                           ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝

🌐 Iniciando servidor...

Endpoints disponibles:
  → Playground interactivo: http://localhost:8000/diabetes-rag/playground
  → Documentación API:      http://localhost:8000/docs
  → Health check:           http://localhost:8000/health
  → Información sistema:    http://localhost:8000/system-info

  → API invoke:             POST http://localhost:8000/diabetes-rag/invoke
  → API batch:              POST http://localhost:8000/diabetes-rag/batch
  → API stream:             POST http://localhost:8000/diabetes-rag/stream

Presiona CTRL+C para detener el servidor
    """)

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
