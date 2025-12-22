"""
SemanticChunker: Chunking inteligente basado en similitud semántica
Utiliza embeddings de OpenAI para determinar puntos de división óptimos
"""

from typing import List, Optional
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_experimental.text_splitter import SemanticChunker as LangChainSemanticChunker
from langchain.schema import Document
from config.settings import settings


class SemanticChunker:
    """
    Implementa chunking semántico inteligente

    Combina análisis de estructura del documento con similitud semántica
    para crear chunks que mantienen coherencia temática.
    """

    def __init__(
        self,
        chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None,
        use_semantic: bool = True
    ):
        """
        Inicializa el chunker

        Args:
            chunk_size: Tamaño objetivo de chunks (usa config si None)
            chunk_overlap: Solapamiento entre chunks (usa config si None)
            use_semantic: Si True, usa chunking semántico; si False, recursivo
        """
        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = chunk_overlap or settings.chunk_overlap
        self.use_semantic = use_semantic

        # Inicializar embeddings para chunking semántico
        if use_semantic:
            self.embeddings = OpenAIEmbeddings(
                api_key=settings.openai_api_key,
                model=settings.embedding_model,
                dimensions=settings.embedding_dimensions
            )
            # SemanticChunker de LangChain
            self.semantic_splitter = LangChainSemanticChunker(
                embeddings=self.embeddings,
                breakpoint_threshold_type="percentile"  # "percentile", "standard_deviation", "interquartile"
            )
        else:
            self.semantic_splitter = None

        # Fallback: RecursiveCharacterTextSplitter
        self.recursive_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=[
                "\n\n\n",  # Múltiples líneas vacías (separación de secciones)
                "\n\n",    # Doble salto (separación de párrafos)
                "\n",      # Salto simple
                ". ",      # Fin de oración
                ", ",      # Comas
                " ",       # Espacios
                ""         # Caracteres
            ],
            is_separator_regex=False,
        )

    def chunk_documents(
        self,
        documents: List[Document],
        strategy: str = "semantic"
    ) -> List[Document]:
        """
        Divide documentos en chunks usando la estrategia especificada

        Args:
            documents: Lista de documentos LangChain
            strategy: "semantic", "recursive", o "hybrid"

        Returns:
            Lista de documentos chunked con metadata preservada
        """
        if strategy == "semantic" and self.use_semantic:
            return self._semantic_chunk(documents)
        elif strategy == "hybrid" and self.use_semantic:
            return self._hybrid_chunk(documents)
        else:
            return self._recursive_chunk(documents)

    def _semantic_chunk(self, documents: List[Document]) -> List[Document]:
        """
        Chunking puramente semántico

        Usa embeddings para detectar cambios semánticos y divide en esos puntos
        """
        chunks = []

        for doc in documents:
            try:
                # SemanticChunker automáticamente divide por similitud
                doc_chunks = self.semantic_splitter.split_documents([doc])

                # Enriquecer metadata
                for i, chunk in enumerate(doc_chunks):
                    chunk.metadata.update({
                        "chunk_index": i,
                        "total_chunks": len(doc_chunks),
                        "chunking_strategy": "semantic",
                        "source_document": doc.metadata.get("source", "unknown")
                    })

                chunks.extend(doc_chunks)
            except Exception as e:
                print(f"Error en chunking semántico para {doc.metadata.get('source')}: {e}")
                # Fallback a recursive
                fallback_chunks = self.recursive_splitter.split_documents([doc])
                for chunk in fallback_chunks:
                    chunk.metadata["chunking_strategy"] = "semantic_fallback"
                chunks.extend(fallback_chunks)

        return chunks

    def _recursive_chunk(self, documents: List[Document]) -> List[Document]:
        """
        Chunking recursivo basado en separadores

        Más rápido pero menos consciente del contexto semántico
        """
        chunks = []

        for doc in documents:
            doc_chunks = self.recursive_splitter.split_documents([doc])

            for i, chunk in enumerate(doc_chunks):
                chunk.metadata.update({
                    "chunk_index": i,
                    "total_chunks": len(doc_chunks),
                    "chunking_strategy": "recursive",
                    "source_document": doc.metadata.get("source", "unknown")
                })

            chunks.extend(doc_chunks)

        return chunks

    def _hybrid_chunk(self, documents: List[Document]) -> List[Document]:
        """
        Estrategia híbrida: Combina recursive y semantic

        1. Primero divide recursivamente en chunks más grandes
        2. Luego refina semánticamente cada chunk grande
        """
        chunks = []

        # Paso 1: División recursiva con chunks más grandes
        large_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size * 2,  # Chunks grandes iniciales
            chunk_overlap=self.chunk_overlap,
            separators=["\n\n\n", "\n\n", "\n"],
        )

        for doc in documents:
            # División inicial
            large_chunks = large_splitter.split_documents([doc])

            # Paso 2: Refinamiento semántico de cada chunk grande
            for large_chunk in large_chunks:
                try:
                    refined_chunks = self.semantic_splitter.split_documents([large_chunk])

                    for i, chunk in enumerate(refined_chunks):
                        chunk.metadata.update({
                            "chunk_index": i,
                            "total_chunks": len(refined_chunks),
                            "chunking_strategy": "hybrid",
                            "source_document": doc.metadata.get("source", "unknown")
                        })

                    chunks.extend(refined_chunks)
                except Exception as e:
                    # Si falla semántico, usa el chunk grande recursivo
                    large_chunk.metadata["chunking_strategy"] = "hybrid_fallback"
                    chunks.append(large_chunk)

        return chunks

    def chunk_text(self, text: str, metadata: Optional[dict] = None) -> List[Document]:
        """
        Chunka texto simple (wrapper de conveniencia)

        Args:
            text: Texto a dividir
            metadata: Metadata opcional para añadir a cada chunk

        Returns:
            Lista de documentos LangChain
        """
        doc = Document(
            page_content=text,
            metadata=metadata or {}
        )

        return self.chunk_documents(
            [doc],
            strategy="semantic" if self.use_semantic else "recursive"
        )


def create_chunker_from_analysis(analysis: dict) -> SemanticChunker:
    """
    Factory function: Crea un chunker optimizado basado en análisis del documento

    Args:
        analysis: Diccionario de análisis de DocumentAnalyzer

    Returns:
        SemanticChunker configurado óptimamente
    """
    return SemanticChunker(
        chunk_size=analysis.get('recommended_chunk_size', settings.chunk_size),
        chunk_overlap=analysis.get('recommended_overlap', settings.chunk_overlap),
        use_semantic=True
    )
