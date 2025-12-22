# Guía de Configuración Rápida
## Qdrant Cloud + OpenAI

---

## 📋 Prerrequisitos

- Cuenta de email válida
- Tarjeta de crédito (para OpenAI, aunque ofrece créditos gratuitos iniciales)

---

## 🔧 Paso 1: Configurar OpenAI

### 1.1 Crear cuenta (si no tienes una)

1. Ir a https://platform.openai.com/signup
2. Registrarse con email
3. Verificar email
4. (Opcional) Añadir método de pago para créditos adicionales

### 1.2 Obtener API Key

1. Ir a https://platform.openai.com/api-keys
2. Click en "Create new secret key"
3. Dar un nombre descriptivo: "RAG-Diabetes-Project"
4. **IMPORTANTE:** Copiar la key inmediatamente (no se puede volver a ver)
5. Guardar en un lugar seguro

**Formato de la key:**
```
sk-proj-abcd1234efgh5678...
```

### 1.3 Verificar créditos

1. Ir a https://platform.openai.com/usage
2. Verificar que tengas créditos disponibles
3. Si no tienes, añadir método de pago

**Costos estimados para este proyecto:**
```
- Embeddings (text-embedding-3-small): ~$0.05
- LLM (gpt-4o-mini): ~$0.20
- Total estimado: < $0.30 USD
```

---

## ☁️ Paso 2: Configurar Qdrant Cloud

### 2.1 Crear cuenta

1. Ir a https://cloud.qdrant.io
2. Click en "Get Started"
3. Registrarse con:
   - Email + contraseña, O
   - GitHub, O
   - Google

4. Verificar email si es necesario

### 2.2 Crear un Cluster

1. Una vez logueado, click en "Create Cluster"

2. Configuración del cluster:
   ```
   Name: diabetes-rag-cluster
   Region: Selecciona el más cercano a ti (ej: US-East, EU-West)
   Configuration: Free 1GB (suficiente para este proyecto)
   ```

3. Click "Create"

4. Esperar ~2-3 minutos mientras se provisiona

### 2.3 Obtener credenciales

1. Una vez creado el cluster, click en él

2. En la página del cluster, verás:
   ```
   Cluster URL: https://abcd1234-efgh-5678-ijkl-9012mnop3456.us-east-1-0.aws.cloud.qdrant.io:6333
   ```

3. Click en "API Keys" en el menú izquierdo

4. Click "Create API Key"
   ```
   Name: rag-diabetes-key
   Permissions: Full Access
   ```

5. **IMPORTANTE:** Copiar la API key inmediatamente

**Formato de las credenciales:**
```
URL: https://[cluster-id].[region].aws.cloud.qdrant.io:6333
API Key: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

---

## 📝 Paso 3: Configurar el Proyecto

### 3.1 Crear archivo .env

En la raíz del proyecto, crear archivo `.env`:

```bash
# En Windows
copy .env.example .env

# En Linux/Mac
cp .env.example .env
```

### 3.2 Editar .env

Abrir `.env` con tu editor favorito y completar:

```env
# OpenAI Configuration
OPENAI_API_KEY=sk-proj-abcd1234efgh5678...  # ← Pegar tu key de OpenAI

# Qdrant Cloud Configuration
QDRANT_URL=https://[tu-cluster-id].[region].aws.cloud.qdrant.io:6333  # ← Pegar URL de Qdrant
QDRANT_API_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...  # ← Pegar API key de Qdrant

# Collection Configuration (dejar como está)
QDRANT_COLLECTION_NAME=diabetes_knowledge_base

# Embedding Model Configuration (dejar como está)
EMBEDDING_MODEL=text-embedding-3-small
EMBEDDING_DIMENSIONS=256

# LLM Configuration (dejar como está)
LLM_MODEL=gpt-4o-mini
LLM_TEMPERATURE=0.1
```

### 3.3 Verificar configuración

Ejecutar script de verificación:

```bash
python -c "from config.settings import settings; print('✅ Configuración correcta')"
```

Si NO hay errores, ¡estás listo!

---

## ✅ Paso 4: Probar el Sistema

### 4.1 Cargar documentos

```bash
python load_documents_to_qdrant.py
```

**Salida esperada:**
```
╔═══════════════════════════════════════════╗
║   SISTEMA RAG - CARGA DE DOCUMENTOS       ║
╚═══════════════════════════════════════════╝

PASO 1: CARGANDO DOCUMENTOS
📄 Cargando: diabetes_tipo_1.txt
   ✓ Cargado: 25,437 caracteres
...
✅ Total documentos cargados: 3

PASO 2: ANÁLISIS DE DOCUMENTOS
📊 Analizando: diabetes_tipo_1.txt
...

PASO 3: CHUNKING SEMÁNTICO Y CARGA A QDRANT
🚀 Cargando chunks a Qdrant Cloud...
✅ Carga completada exitosamente

VISUALIZACIÓN DE LA COLECCIÓN EN QDRANT
📦 Colección: diabetes_knowledge_base
   Vectores totales: 182
   ✓ Colección lista para uso
```

### 4.2 Ejecutar evaluación

```bash
python -m src.evaluation.evaluator
```

### 4.3 Iniciar servidor

```bash
python server.py
```

Abrir: http://localhost:8000/diabetes-rag/playground

---

## 🛠️ Troubleshooting

### Error: "Invalid API key" (OpenAI)

**Causa:** API key incorrecta o sin créditos

**Solución:**
1. Verificar que la key en `.env` sea correcta (empieza con `sk-proj-`)
2. Ir a https://platform.openai.com/usage y verificar créditos
3. Si no tienes créditos, añadir método de pago

### Error: "Could not connect to Qdrant"

**Causa:** URL o API key de Qdrant incorrectos

**Solución:**
1. Ir a https://cloud.qdrant.io
2. Click en tu cluster
3. Verificar que la URL en `.env` coincida exactamente
4. Verificar que la API key sea la correcta
5. Asegurarse de que el cluster esté "Running" (no detenido)

### Error: "Collection not found"

**Causa:** No has ejecutado `load_documents_to_qdrant.py`

**Solución:**
```bash
python load_documents_to_qdrant.py
```

### Error: "Rate limit exceeded" (OpenAI)

**Causa:** Demasiadas peticiones en poco tiempo

**Solución:**
1. Esperar 60 segundos
2. Reducir `retriever_top_k` en `config/settings.py`
3. Usar plan de pago de OpenAI (no free tier)

---

## 💰 Costos Estimados

### OpenAI
```
Carga inicial (embeddings):
  ~100,000 tokens × $0.00002/1K = $0.002

Evaluación (19 preguntas):
  Embeddings: 19 × 50 tokens × $0.00002/1K = $0.00002
  LLM: 19 × 300 tokens × $0.00015/1K = $0.00085

Total OpenAI: < $0.01 USD
```

### Qdrant Cloud
```
Free tier: $0.00
(1GB storage, suficiente para este proyecto)
```

### Total del Proyecto
```
~$0.01 USD (prácticamente gratis)
```

---

## 🔒 Seguridad

### ⚠️ IMPORTANTE: Nunca compartas tus API keys

1. **NO** subir `.env` a Git (ya está en `.gitignore`)
2. **NO** compartir screenshots con keys visibles
3. **NO** hardcodear keys en el código
4. **SÍ** usar variables de entorno (`.env`)

### Si accidentalmente expones una key:

**OpenAI:**
1. Ir a https://platform.openai.com/api-keys
2. Click en la key expuesta
3. Click "Revoke"
4. Crear una nueva key

**Qdrant:**
1. Ir a https://cloud.qdrant.io
2. Tu cluster → API Keys
3. Eliminar la key comprometida
4. Crear una nueva

---

## 📚 Recursos Adicionales

- **OpenAI Docs:** https://platform.openai.com/docs
- **Qdrant Docs:** https://qdrant.tech/documentation/
- **LangChain Docs:** https://python.langchain.com/docs/
- **FastAPI Docs:** https://fastapi.tiangolo.com/

---

## ✅ Checklist Final

Antes de ejecutar el proyecto, verifica:

- [ ] Cuenta de OpenAI creada
- [ ] API key de OpenAI obtenida
- [ ] Cuenta de Qdrant Cloud creada
- [ ] Cluster de Qdrant creado y en estado "Running"
- [ ] URL y API key de Qdrant obtenidas
- [ ] Archivo `.env` creado y completado
- [ ] Dependencias instaladas (`pip install -r requirements.txt`)
- [ ] Configuración verificada (sin errores al importar settings)

¡Estás listo para empezar! 🚀

---

**Última actualización:** 2025-12-22
