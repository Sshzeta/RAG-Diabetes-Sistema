# Sistema RAG - Diabetes Tipo 1 y Tipo 2

Sistema completo de Recuperación y Generación Aumentada (RAG) para consultas sobre diabetes, implementado con el stack tecnológico 2025: **LangChain + Qdrant Cloud + OpenAI**.

## 📋 Descripción del Proyecto

Este proyecto implementa un sistema RAG completo que permite consultar información médica actualizada sobre diabetes tipo 1 y tipo 2. El sistema:

- ✅ Analiza documentos médicos para determinar estrategias de chunking óptimas
- ✅ Implementa **SemanticChunker** para división inteligente del contenido
- ✅ Indexa documentos en **Qdrant Cloud** con embeddings de **OpenAI**
- ✅ Proporciona un sistema de consulta usando **LangChain** y **LangGraph**
- ✅ Incluye evaluación rigurosa con datasets de preguntas respondibles y no respondibles
- ✅ Se despliega con **LangServe** ofreciendo un playground interactivo

## 🏗️ Arquitectura del Sistema

```
┌─────────────────┐
│   Documentos    │  (3 archivos TXT sobre diabetes)
│   sobre         │
│   Diabetes      │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────────────┐
│  Análisis de Documentos                     │
│  - Estructura detectada                     │
│  - Estrategia de chunking determinada       │
└────────┬────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────┐
│  SemanticChunker                            │
│  - División basada en similitud semántica   │
│  - Tamaños optimizados por documento        │
│  - Overlap inteligente                      │
└────────┬────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────┐
│  Embeddings (OpenAI text-embedding-3-small) │
│  - Dimensiones: 256                         │
└────────┬────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────┐
│  Qdrant Cloud                               │
│  - Colección: diabetes_knowledge_base       │
│  - Metadata enriquecida                     │
└────────┬────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────┐
│  Sistema RAG (LangChain + LangGraph)        │
│  - Retriever configurado                    │
│  - Evaluación de relevancia                 │
│  - Generación con GPT-4o-mini               │
└────────┬────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────┐
│  LangServe API + Playground                 │
│  - Endpoints REST                           │
│  - Interfaz interactiva                     │
└─────────────────────────────────────────────┘
```

## 🚀 Inicio Rápido

### 1. Requisitos Previos

- Python 3.13+
- Cuenta de OpenAI con API key
- Cuenta de Qdrant Cloud con cluster creado

### 2. Instalación

```bash
# Clonar repositorio (o descomprimir proyecto)
cd RAG-Tarea

# Crear entorno virtual (si no existe)
python -m venv .venv

# Activar entorno virtual
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

### 3. Agregar Documentos (Opcional)

El sistema ya incluye 3 documentos TXT sobre diabetes. Puedes agregar más documentos en `data/raw/`:

- **TXT**: Archivos de texto plano
- **PDF**: Documentos PDF (se procesarán todas las páginas)
- **DOCX**: Documentos Microsoft Word

Ejemplo:
```bash
# Copiar un archivo DOCX
cp mi_documento.docx data/raw/
```

### 4. Configuración

Crear archivo `.env` en la raíz del proyecto:

```env
# OpenAI Configuration
OPENAI_API_KEY=tu_api_key_de_openai

# Qdrant Cloud Configuration
QDRANT_URL=https://tu-cluster.qdrant.io
QDRANT_API_KEY=tu_api_key_de_qdrant

# Collection Configuration
QDRANT_COLLECTION_NAME=diabetes_knowledge_base

# Embedding Model Configuration
EMBEDDING_MODEL=text-embedding-3-small
EMBEDDING_DIMENSIONS=256

# LLM Configuration
LLM_MODEL=gpt-4o-mini
LLM_TEMPERATURE=0.1
```

**¿Cómo obtener las credenciales?**

**OpenAI:**
1. Ir a https://platform.openai.com/api-keys
2. Crear una nueva API key
3. Copiar y pegar en `.env`

**Qdrant Cloud:**
1. Crear cuenta en https://cloud.qdrant.io
2. Crear un nuevo cluster (Free tier disponible)
3. Copiar URL del cluster y API key
4. Pegar en `.env`

### 4. Cargar Documentos a Qdrant

```bash
python load_documents_to_qdrant.py
```

Este script:
- Carga documentos en formatos **TXT, PDF y DOCX** desde `data/raw/`
- Analiza cada documento para determinar estructura y contenido
- Determina estrategia de chunking óptima para cada uno
- Aplica SemanticChunker
- Genera embeddings
- Carga todo a Qdrant Cloud
- Muestra estadísticas de la colección

**Formatos soportados:**
- `.txt` - Archivos de texto plano
- `.pdf` - Documentos PDF multipágina
- `.docx` - Documentos Microsoft Word (nuevo)

### 5. Ejecutar Evaluación

```bash
python -m src.evaluation.evaluator
```

Evalúa el sistema con:
- 11 preguntas respondibles
- 6 preguntas no respondibles
- Calcula métricas (Accuracy, Precision, Recall, F1-Score)
- Genera reporte detallado

### 6. Iniciar Servidor LangServe

```bash
python server.py
```

Luego abrir en el navegador:
- **Interfaz web mejorada en español:** http://localhost:8000 (recomendado)
  - Menú desplegable con ejemplos de consultas
  - Formato mejorado con markdown
  - UI responsive y moderna
- **Playground LangServe:** http://localhost:8000/diabetes-rag/playground
- **Documentación API:** http://localhost:8000/docs
- **Info del sistema:** http://localhost:8000/system-info

## 📁 Estructura del Proyecto

```
RAG-Tarea/
├── .env                          # Configuración (crear desde .env.example)
├── .env.example                  # Plantilla de configuración
├── requirements.txt              # Dependencias Python
├── README.md                     # Este archivo
├── load_documents_to_qdrant.py   # Script de carga (soporta TXT, PDF, DOCX)
├── server.py                     # Servidor LangServe
│
├── config/
│   └── settings.py               # Configuración centralizada
│
├── data/
│   ├── raw/                      # Documentos fuente (TXT, PDF o DOCX)
│   │   ├── diabetes_tipo_1.txt
│   │   ├── diabetes_tipo_2.txt
│   │   ├── comparacion_diabetes_tipos.txt
│   │   └── *.docx               # Archivos Word opcionales
│   └── processed/                # Resultados generados
│       ├── document_analysis.json
│       └── evaluation_results.csv
│
└── src/
    ├── chunking/                 # Módulos de chunking
    │   ├── document_analyzer.py  # Análisis de documentos
    │   └── semantic_chunker.py   # SemanticChunker
    ├── rag/                      # Sistema RAG
    │   └── rag_system.py         # Implementación completa
    └── evaluation/               # Evaluación
        ├── evaluation_datasets.py # Datasets de preguntas
        └── evaluator.py          # Sistema de evaluación
```

## 🎯 Componentes Clave

### 1. Análisis de Documentos (`document_analyzer.py`)

Analiza cada documento para determinar:
- Tipo de estructura (guía médica, artículo científico, etc.)
- Número de secciones y niveles de jerarquía
- Longitud promedio de párrafos
- Presencia de listas numeradas/viñetas

**Estrategia resultante:**
```python
{
    "chunking_strategy": "semantic_by_section",
    "recommended_chunk_size": 1200,
    "recommended_overlap": 250,
    "reasoning": "Guía médica con secciones bien definidas..."
}
```

### 2. SemanticChunker (`semantic_chunker.py`)

Implementa tres estrategias de chunking:

1. **Semántico puro:** Usa embeddings para detectar cambios semánticos
2. **Recursivo:** División por separadores jerárquicos
3. **Híbrido:** Combina ambos enfoques

**Ventajas del chunking semántico:**
- Mantiene coherencia temática
- Respeta límites de conceptos
- Mejor contexto para el retriever

### 3. Sistema RAG (`rag_system.py`)

Implementado con LangGraph para flujo con estado:

```
Pregunta → Retrieve → Evaluar Relevancia
                           ↓
            ┌──────────────┴───────────────┐
            ↓                              ↓
      [Contexto relevante]         [Sin contexto]
            ↓                              ↓
    Generar respuesta              "No tengo información"
            ↓
      Respuesta + Fuentes
```

### 4. Evaluación (`evaluator.py`)

Métricas calculadas:
- **Accuracy:** % de respuestas correctas
- **Precision:** De las que respondió, % correctas
- **Recall:** De las respondibles, % que respondió
- **F1-Score:** Media armónica de precision y recall

## 📊 Datasets de Evaluación

### Preguntas Respondibles (11)
Ejemplos:
- "¿Cuál es la diferencia principal entre diabetes tipo 1 y tipo 2?"
- "¿Qué medicamentos recomienda la ADA 2024 para diabetes tipo 2?"
- "¿Cuáles son las complicaciones microvasculares de la diabetes?"
- "¿Qué son los agonistas del receptor de GLP-1?"
- "¿Cuáles son los factores de riesgo para desarrollar diabetes tipo 2?"

### Preguntas No Respondibles (6)
Ejemplos:
- "¿Cuál es el tratamiento para la artritis reumatoide?" (otra enfermedad)
- "¿Cuánto cuesta el tratamiento en México?" (no cubierto)
- "¿Cómo se diagnostica el Alzheimer?" (fuera de alcance)
- "¿Qué dice la legislación española sobre cobertura de insulina?" (no cubierto)

El sistema debe **rechazar correctamente** estas preguntas.

## 🌐 API Endpoints (LangServe)

### POST /diabetes-rag/invoke
Consulta única:
```bash
curl -X POST "http://localhost:8000/diabetes-rag/invoke" \
  -H "Content-Type: application/json" \
  -d '{"input": {"question": "¿Qué es la diabetes tipo 1?"}}'
```

### POST /diabetes-rag/batch
Múltiples consultas:
```bash
curl -X POST "http://localhost:8000/diabetes-rag/batch" \
  -H "Content-Type: application/json" \
  -d '{"inputs": [
    {"question": "¿Qué es HbA1c?"},
    {"question": "¿Cuál es el objetivo de HbA1c?"}
  ]}'
```

### GET /diabetes-rag/playground
Interfaz web interactiva para probar el sistema.

## 📄 Entregables

✅ **a) URL del servicio desplegado en LangServe:**
- Playground: `http://localhost:8000/diabetes-rag/playground`
- Documentación: `http://localhost:8000/docs`

✅ **b) Código de carga de documentos:**
- Archivo: `load_documents_to_qdrant.py`
- Documentación de estrategias: `ESTRATEGIA_CHUNKING.md`
- Análisis automático: `data/processed/document_analysis.json`

✅ **c) Set de preguntas:**
- Archivo: `src/evaluation/evaluation_datasets.py`
- 11 preguntas respondibles
- 6 preguntas no respondibles
- Total: 17 preguntas de evaluación
- Evaluador automático: `src/evaluation/evaluator.py`

## 🔧 Configuración Avanzada

### Ajustar parámetros del retriever

En `config/settings.py`:
```python
retriever_top_k: int = 5           # Número de chunks a recuperar
retriever_score_threshold: float = 0.7  # Umbral de similitud
```

### Cambiar modelo de embeddings

```env
EMBEDDING_MODEL=text-embedding-3-large
EMBEDDING_DIMENSIONS=1024
```

**Nota:** Cambiar dimensiones requiere recrear la colección:
```bash
python load_documents_to_qdrant.py --recreate
```

### Cambiar modelo LLM

```env
LLM_MODEL=gpt-4o
LLM_TEMPERATURE=0.0
```

## 🐛 Troubleshooting

### Error: "Could not connect to Qdrant"
- Verificar que `QDRANT_URL` y `QDRANT_API_KEY` sean correctos
- Comprobar que el cluster de Qdrant esté activo

### Error: "Invalid API key" (OpenAI)
- Verificar que `OPENAI_API_KEY` sea válida
- Comprobar que tenga créditos disponibles

### Error: "Collection not found"
- Ejecutar primero: `python load_documents_to_qdrant.py`

### El sistema responde a preguntas que no debería
- Ajustar `retriever_score_threshold` (aumentar para ser más estricto)
- Revisar prompt de evaluación de relevancia

## 📚 Documentación Adicional

- **ESTRATEGIA_CHUNKING.md**: Detalles sobre las estrategias de chunking y justificaciones
- **data/processed/document_analysis.json**: Análisis automático de cada documento
- **data/processed/evaluation_results.csv**: Resultados detallados de evaluación

## 🛠️ Stack Tecnológico

- **Python:** 3.13+
- **LangChain:** 0.3.13 - Orchestración
- **LangGraph:** 0.2.59 - Workflow con estado
- **Qdrant:** 1.12.1 - Vector database
- **OpenAI:** 1.59.5 - Embeddings y LLM
- **LangServe:** 0.3.0 - API deployment
- **FastAPI:** 0.115.6 - Web framework
- **Pydantic:** 2.10.4 - Configuración
- **Document Loaders:**
  - PyPDF (5.1.0) - Procesamiento de PDFs
  - python-docx (1.1.2) + docx2txt (0.9) - Procesamiento de Word

## 📝 Licencia

Este proyecto fue desarrollado como tarea académica para el curso de RAG 2025.

## 👥 Autor

Sistema RAG - Tarea Diabetes
Implementación completa del stack LangChain + Qdrant + OpenAI

---

**¿Necesitas ayuda?** Revisa la documentación en `/docs` o los ejemplos en `src/evaluation/evaluation_datasets.py`
