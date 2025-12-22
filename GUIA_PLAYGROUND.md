# Guia del Playground - Sistema RAG Diabetes

## Acceso

**URL:** http://localhost:8000/diabetes-rag/playground

## Como Usar el Playground

### 1. Interfaz del Playground

El playground de LangServe te proporciona una interfaz web interactiva para probar el sistema RAG sin necesidad de programar.

### 2. Formato de Entrada

En el campo de input del playground, simplemente escribe tu pregunta como texto plano:

```
Cual es la diferencia entre diabetes tipo 1 y tipo 2?
```

O si estas usando la API directamente via JSON:

```json
{
  "question": "Cual es la diferencia entre diabetes tipo 1 y tipo 2?"
}
```

### 3. Preguntas de Ejemplo

Simplemente escribe estas preguntas en el campo de texto del playground:

#### Preguntas que el sistema PUEDE responder:

1. Cual es la diferencia principal entre diabetes tipo 1 y tipo 2?
2. Cuales son los sintomas de la diabetes tipo 1?
3. Que medicamentos recomienda la ADA 2024 para diabetes tipo 2?
4. Cuales son las complicaciones microvasculares de la diabetes?
5. Cual es el objetivo de HbA1c recomendado?
6. Que es la cetoacidosis diabetica?
7. Que son los agonistas del receptor de GLP-1?
8. La diabetes tipo 2 es prevenible?
9. Que es el Tiempo en Rango (TIR)?
10. Que papel juega la insulina en el tratamiento de la diabetes tipo 1?

#### Preguntas que el sistema debe RECHAZAR:

1. Como se trata la artritis reumatoide?
2. Que marca de medidor de glucosa es la mejor?
3. Cuanto cuesta el tratamiento en Mexico?

### 4. Interpretar la Respuesta

El sistema devuelve un JSON con la estructura:

```json
{
  "answer": "La respuesta detallada...",
  "question": "Tu pregunta original"
}
```

**Respuestas validas incluyen:**
- Respuesta con informacion detallada
- Citas de fuentes (chunks especificos)
- Mensaje de rechazo si la pregunta esta fuera de alcance

### 5. Otros Endpoints Disponibles

- **Documentacion completa:** http://localhost:8000/docs
- **Health check:** http://localhost:8000/health
- **System info:** http://localhost:8000/system-info

### 6. Probar con CURL (alternativa)

```bash
curl -X POST "http://localhost:8000/diabetes-rag/invoke" \
  -H "Content-Type: application/json" \
  -d "{\"input\": {\"question\": \"Que es la diabetes tipo 1?\"}}"
```

### 7. Probar con Python (alternativa)

```python
import requests

response = requests.post(
    "http://localhost:8000/diabetes-rag/invoke",
    json={"input": {"question": "Que es la diabetes tipo 1?"}}
)

result = response.json()
print(result["output"]["answer"])
```

## Notas Importantes

1. El sistema SOLO responde preguntas sobre diabetes tipo 1 y tipo 2
2. Las respuestas estan basadas en los documentos indexados (guias ADA 2024, SEMERGEN)
3. Si no tiene informacion suficiente, el sistema lo indica claramente
4. Todas las respuestas incluyen citas de las fuentes consultadas

## Resolucion de Problemas

**Error 422 (Validation Error):**
- Verifica que estas enviando el formato JSON correcto
- Asegurate de incluir ambos campos: "question" e "input"

**Error de conexion:**
- Verifica que el servidor este corriendo: `python server.py`
- Comprueba que estas usando el puerto correcto (8000)

**Respuestas incorrectas o incompletas:**
- Puede que la coleccion no este completamente cargada
- Ejecuta: `python load_documents_to_qdrant.py`

## Soporte

Para mas informacion, consulta:
- README.md - Documentacion general
- PROYECTO_COMPLETADO.md - Resumen del proyecto
- ESTRATEGIA_CHUNKING.md - Detalles tecnicos del chunking
