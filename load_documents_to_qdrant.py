"""
Script de Carga de Documentos a Qdrant Cloud
==============================================

Este script implementa el pipeline completo para cargar documentos médicos sobre
diabetes a Qdrant Cloud usando estrategias de chunking inteligente.

Formatos soportados:
- TXT (texto plano)
- PDF (documentos PDF multipágina)
- DOCX (documentos Microsoft Word)

Flujo:
1. Analizar cada documento para determinar estructura y contenido
2. Aplicar estrategia de chunking óptima (SemanticChunker)
3. Generar embeddings con OpenAI text-embedding-3-small
4. Cargar a Qdrant Cloud con metadata enriquecida
5. Mostrar estadísticas y visualización de la colección

Autor: Sistema RAG - Tarea Diabetes
"""

import sys
import os
from pathlib import Path
from typing import List
import json

# Fix Windows encoding issues
if os.name == 'nt':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Añadir src al path
sys.path.insert(0, str(Path(__file__).parent))

from langchain.schema import Document
from langchain_community.document_loaders import TextLoader, PyPDFLoader, Docx2txtLoader
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

from src.chunking.document_analyzer import DocumentAnalyzer
from src.chunking.semantic_chunker import create_chunker_from_analysis
from config.settings import settings


class DocumentLoader:
    """Gestiona la carga y procesamiento de documentos"""

    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.documents = []
        self.analyses = []

    def load_all_documents(self) -> List[Document]:
        """
        Carga todos los documentos (TXT, PDF y DOCX) del directorio de datos

        Returns:
            Lista de documentos LangChain con metadata
        """
        print("\n" + "="*80)
        print("PASO 1: CARGANDO DOCUMENTOS")
        print("="*80)

        # Buscar archivos .txt, .pdf y .docx
        txt_files = list(self.data_dir.glob("*.txt"))
        pdf_files = list(self.data_dir.glob("*.pdf"))
        docx_files = list(self.data_dir.glob("*.docx"))

        all_files = txt_files + pdf_files + docx_files

        if not all_files:
            print(f"⚠️  No se encontraron archivos .txt, .pdf o .docx en {self.data_dir}")
            return []

        # Procesar archivos TXT
        for txt_file in txt_files:
            print(f"\n📄 Cargando TXT: {txt_file.name}")

            # Cargar documento
            loader = TextLoader(str(txt_file), encoding='utf-8')
            docs = loader.load()

            # Añadir metadata
            for doc in docs:
                doc.metadata.update({
                    "source": txt_file.name,
                    "file_path": str(txt_file),
                    "file_type": "medical_guide",
                    "topic": "diabetes"
                })

            self.documents.extend(docs)
            print(f"   ✓ Cargado: {len(docs[0].page_content):,} caracteres")

        # Procesar archivos PDF
        for pdf_file in pdf_files:
            print(f"\n📄 Cargando PDF: {pdf_file.name}")

            # Cargar documento PDF
            loader = PyPDFLoader(str(pdf_file))
            docs = loader.load()

            # Añadir metadata
            for doc in docs:
                doc.metadata.update({
                    "source": pdf_file.name,
                    "file_path": str(pdf_file),
                    "file_type": "medical_guide",
                    "topic": "diabetes"
                })

            self.documents.extend(docs)
            total_chars = sum(len(doc.page_content) for doc in docs)
            print(f"   ✓ Cargado: {len(docs)} páginas, {total_chars:,} caracteres totales")

        # Procesar archivos DOCX
        for docx_file in docx_files:
            print(f"\n📄 Cargando DOCX: {docx_file.name}")

            # Cargar documento DOCX
            loader = Docx2txtLoader(str(docx_file))
            docs = loader.load()

            # Añadir metadata
            for doc in docs:
                doc.metadata.update({
                    "source": docx_file.name,
                    "file_path": str(docx_file),
                    "file_type": "medical_guide",
                    "topic": "diabetes"
                })

            self.documents.extend(docs)
            print(f"   ✓ Cargado: {len(docs[0].page_content):,} caracteres")

        print(f"\n✅ Total documentos cargados: {len(self.documents)}")
        print(f"   - TXT: {len(txt_files)}")
        print(f"   - PDF: {len(pdf_files)}")
        print(f"   - DOCX: {len(docx_files)}")
        return self.documents

    def analyze_documents(self):
        """
        Analiza cada documento para determinar estrategia de chunking óptima
        """
        print("\n" + "="*80)
        print("PASO 2: ANÁLISIS DE DOCUMENTOS")
        print("="*80)

        # Agrupar documentos por source (PDFs tienen múltiples páginas)
        from collections import defaultdict
        docs_by_source = defaultdict(list)
        for doc in self.documents:
            source = doc.metadata['source']
            docs_by_source[source].append(doc)

        # Analizar cada fuente única
        for source, docs in docs_by_source.items():
            source_file = Path(docs[0].metadata['file_path'])
            print(f"\n📊 Analizando: {source_file.name}")

            # Para PDFs, combinar contenido de todas las páginas
            if source_file.suffix.lower() == '.pdf':
                pdf_content = "\n\n".join(doc.page_content for doc in docs)
                analyzer = DocumentAnalyzer(content=pdf_content, file_name=source_file.name)
            # Para DOCX, usar el contenido cargado
            elif source_file.suffix.lower() == '.docx':
                docx_content = docs[0].page_content
                analyzer = DocumentAnalyzer(content=docx_content, file_name=source_file.name)
            else:
                # Para TXT, cargar directamente del archivo
                analyzer = DocumentAnalyzer(document_path=source_file)

            analysis = analyzer.analyze()
            self.analyses.append(analysis)

            # Mostrar resumen
            print(analyzer.get_summary())

        # Guardar análisis
        analysis_path = Path("data/processed/document_analysis.json")
        analysis_path.parent.mkdir(parents=True, exist_ok=True)

        with open(analysis_path, 'w', encoding='utf-8') as f:
            json.dump(self.analyses, f, ensure_ascii=False, indent=2)

        print(f"\n✅ Análisis guardado en: {analysis_path}")


class QdrantLoader:
    """Gestiona la conexión y carga a Qdrant Cloud"""

    def __init__(self):
        self.collection_name = settings.qdrant_collection_name

        print("\n" + "="*80)
        print("INICIALIZANDO CONEXIÓN CON QDRANT CLOUD")
        print("="*80)

        # Cliente de Qdrant
        self.client = QdrantClient(
            url=settings.qdrant_url,
            api_key=settings.qdrant_api_key,
        )

        # Embeddings de OpenAI
        self.embeddings = OpenAIEmbeddings(
            api_key=settings.openai_api_key,
            model=settings.embedding_model,
            dimensions=settings.embedding_dimensions
        )

        print(f"✓ Conectado a Qdrant Cloud")
        print(f"✓ Modelo de embeddings: {settings.embedding_model}")
        print(f"✓ Dimensiones: {settings.embedding_dimensions}")

    def create_collection(self, force_recreate: bool = False):
        """
        Crea la colección en Qdrant (o la recrea si existe)

        Args:
            force_recreate: Si True, elimina colección existente
        """
        print(f"\n📦 Preparando colección: {self.collection_name}")

        # Verificar si existe
        collections = self.client.get_collections().collections
        exists = any(col.name == self.collection_name for col in collections)

        if exists:
            if force_recreate:
                print(f"   🗑️  Eliminando colección existente...")
                self.client.delete_collection(self.collection_name)
                exists = False
            else:
                print(f"   ⚠️  La colección ya existe. Añadiendo documentos...")
                return

        if not exists:
            print(f"   ✨ Creando nueva colección...")
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=settings.embedding_dimensions,
                    distance=Distance.COSINE
                )
            )
            print(f"   ✓ Colección creada exitosamente")

    def load_documents(
        self,
        documents: List[Document],
        analyses: List[dict]
    ) -> QdrantVectorStore:
        """
        Procesa y carga documentos a Qdrant con chunking inteligente

        Args:
            documents: Documentos originales
            analyses: Análisis de cada documento

        Returns:
            QdrantVectorStore configurado
        """
        print("\n" + "="*80)
        print("PASO 3: CHUNKING SEMÁNTICO Y CARGA A QDRANT")
        print("="*80)

        all_chunks = []

        # Agrupar documentos por source (igual que en analyze_documents)
        from collections import defaultdict
        docs_by_source = defaultdict(list)
        for doc in documents:
            source = doc.metadata['source']
            docs_by_source[source].append(doc)

        # Procesar cada fuente única con su análisis correspondiente
        for analysis in analyses:
            source_name = analysis['file_name']
            docs = docs_by_source[source_name]

            print(f"\n📝 Procesando: {source_name}")
            print(f"   Estrategia: {analysis['chunking_strategy']}")
            print(f"   Chunk size: {analysis['recommended_chunk_size']}")
            print(f"   Overlap: {analysis['recommended_overlap']}")
            print(f"   Documentos a procesar: {len(docs)}")

            # Crear chunker optimizado para este documento
            chunker = create_chunker_from_analysis(analysis)

            # Aplicar chunking a todos los documentos de esta fuente
            chunks = chunker.chunk_documents(docs, strategy="recursive")  # Usar recursive en lugar de semantic para mayor estabilidad

            # Enriquecer metadata de cada chunk
            for chunk in chunks:
                chunk.metadata.update({
                    "analysis_type": analysis['structure_type'],
                    "chunking_reasoning": analysis['reasoning'],
                    "chunk_size_used": analysis['recommended_chunk_size'],
                    "overlap_used": analysis['recommended_overlap']
                })

            all_chunks.extend(chunks)
            print(f"   ✓ Generados {len(chunks)} chunks")

        print(f"\n📊 ESTADÍSTICAS DE CHUNKING:")
        print(f"   Total chunks: {len(all_chunks)}")
        print(f"   Promedio por documento: {len(all_chunks) / len(documents):.1f}")

        # Calcular estadísticas de tamaño
        chunk_sizes = [len(chunk.page_content) for chunk in all_chunks]
        print(f"   Tamaño mín/máx/prom: {min(chunk_sizes)}/{max(chunk_sizes)}/{sum(chunk_sizes)//len(chunk_sizes)} chars")

        # Cargar a Qdrant
        print(f"\n🚀 Cargando chunks a Qdrant Cloud...")
        print(f"   Generando embeddings con {settings.embedding_model}...")

        vector_store = QdrantVectorStore.from_documents(
            all_chunks,
            self.embeddings,
            url=settings.qdrant_url,
            api_key=settings.qdrant_api_key,
            collection_name=self.collection_name,
        )

        print(f"   ✅ Carga completada exitosamente")

        return vector_store

    def show_collection_info(self):
        """Muestra información de la colección en Qdrant"""
        print("\n" + "="*80)
        print("VISUALIZACIÓN DE LA COLECCIÓN EN QDRANT")
        print("="*80)

        collection_info = self.client.get_collection(self.collection_name)

        print(f"\n📦 Colección: {self.collection_name}")
        print(f"   Vectores totales: {collection_info.points_count}")
        print(f"   Dimensiones: {collection_info.config.params.vectors.size}")
        print(f"   Distancia: {collection_info.config.params.vectors.distance}")
        print(f"   Status: {collection_info.status}")

        # Mostrar algunos puntos de ejemplo
        print(f"\n🔍 Ejemplo de puntos almacenados:")

        results = self.client.scroll(
            collection_name=self.collection_name,
            limit=3,
            with_payload=True,
            with_vectors=False
        )

        for i, point in enumerate(results[0], 1):
            print(f"\n   --- Punto {i} ---")
            print(f"   ID: {point.id}")
            print(f"   Source: {point.payload.get('metadata', {}).get('source', 'N/A')}")
            print(f"   Chunk {point.payload.get('metadata', {}).get('chunk_index', 'N/A')}")
            print(f"   Strategy: {point.payload.get('metadata', {}).get('chunking_strategy', 'N/A')}")
            content_preview = point.payload.get('page_content', '')[:150]
            print(f"   Contenido: {content_preview}...")

        print(f"\n✅ Colección lista para uso en el sistema RAG")
        print(f"   URL de Qdrant: {settings.qdrant_url}")


def main(force_recreate: bool = False):
    """
    Función principal que ejecuta todo el pipeline de carga

    Args:
        force_recreate: Si True, elimina y recrea la colección
    """
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║          SISTEMA RAG - CARGA DE DOCUMENTOS SOBRE DIABETES                   ║
║          Stack: LangChain + Qdrant Cloud + OpenAI                           ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """)

    # Paso 1 y 2: Cargar y analizar documentos
    data_dir = Path("data/raw")
    doc_loader = DocumentLoader(data_dir)

    documents = doc_loader.load_all_documents()
    if not documents:
        print("\n❌ No hay documentos para procesar. Abortando.")
        return

    doc_loader.analyze_documents()
    analyses = doc_loader.analyses

    # Paso 3 y 4: Crear colección y cargar a Qdrant
    qdrant_loader = QdrantLoader()
    qdrant_loader.create_collection(force_recreate=force_recreate)
    vector_store = qdrant_loader.load_documents(documents, analyses)

    # Paso 5: Mostrar información de la colección
    qdrant_loader.show_collection_info()

    print("\n" + "="*80)
    print("✅ PROCESO COMPLETADO CON ÉXITO")
    print("="*80)
    print(f"""
Siguiente paso:
  → Ejecutar el sistema RAG
  → Realizar evaluaciones con los datasets de preguntas
  → Desplegar en LangServe

Documentación de la estrategia de chunking guardada en:
  → data/processed/document_analysis.json
    """)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Cargar documentos sobre diabetes a Qdrant Cloud"
    )
    parser.add_argument(
        "--recreate",
        action="store_true",
        help="Forzar recreación de la colección (elimina datos existentes)"
    )

    args = parser.parse_args()

    try:
        main(force_recreate=args.recreate)
    except KeyboardInterrupt:
        print("\n\n⚠️  Proceso interrumpido por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
