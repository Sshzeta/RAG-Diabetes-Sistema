"""
Sistema RAG Completo para Consultas sobre Diabetes
===================================================

Implementa un sistema RAG (Retrieval-Augmented Generation) usando:
- LangChain para orchestración
- LangGraph para workflow con estado
- Qdrant como vector store
- OpenAI para embeddings y LLM

El sistema maneja:
1. Consultas sobre información disponible en los documentos
2. Detección de preguntas fuera de alcance
3. Respuestas con contexto y fuentes
"""

from typing import TypedDict, Annotated, Sequence, List, Dict
import operator
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from langgraph.graph import StateGraph, END
from qdrant_client import QdrantClient

from config.settings import settings


# Estado del grafo RAG
class RAGState(TypedDict):
    """Estado que fluye a través del grafo de RAG"""
    messages: Annotated[Sequence[BaseMessage], operator.add]
    question: str
    context: List[str]
    has_context: bool
    sources: List[Dict]
    final_answer: str


class DiabetesRAGSystem:
    """
    Sistema RAG especializado en consultas sobre diabetes

    Características:
    - Retrieval inteligente desde Qdrant
    - Evaluación de relevancia del contexto
    - Detección de preguntas fuera de alcance
    - Respuestas con citas de fuentes
    """

    def __init__(self):
        """Inicializa el sistema RAG"""

        # Embeddings
        self.embeddings = OpenAIEmbeddings(
            api_key=settings.openai_api_key,
            model=settings.embedding_model,
            dimensions=settings.embedding_dimensions
        )

        # LLM
        self.llm = ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.llm_model,
            temperature=settings.llm_temperature
        )

        # Vector Store de Qdrant
        self.client = QdrantClient(
            url=settings.qdrant_url,
            api_key=settings.qdrant_api_key
        )

        self.vector_store = QdrantVectorStore(
            client=self.client,
            collection_name=settings.qdrant_collection_name,
            embedding=self.embeddings
        )

        # Retriever configurado
        self.retriever = self.vector_store.as_retriever(
            search_type="similarity_score_threshold",
            search_kwargs={
                "k": settings.retriever_top_k,
                "score_threshold": settings.retriever_score_threshold
            }
        )

        # Prompts
        self._setup_prompts()

        # Construir grafo de LangGraph
        self.app = self._build_graph()

    def _setup_prompts(self):
        """Configura los templates de prompts optimizados"""

        # Prompt para el sistema RAG principal
        self.rag_prompt = ChatPromptTemplate.from_messages([
            ("system", """Eres un asistente médico especializado en diabetes tipos 1 y 2.

Tu rol es responder preguntas sobre diabetes basándote ÚNICAMENTE en el contexto proporcionado.

REGLAS CRÍTICAS:
1. Si el contexto contiene información relevante para responder la pregunta: Responde de forma clara, precisa y completa
2. Si el contexto NO contiene información suficiente: Responde EXACTAMENTE "No tengo información suficiente para responder esa pregunta con precisión."
3. NUNCA inventes información ni uses conocimiento externo
4. Cita aspectos específicos del contexto cuando sea apropiado
5. Si la pregunta es ambigua, pide aclaración
6. Mantén un tono profesional pero accesible

Contexto recuperado:
{context}

Si el contexto está vacío o no es relevante, indica que no tienes información suficiente."""),
            ("human", "{question}")
        ])

        # Prompt para evaluación de relevancia
        self.relevance_prompt = ChatPromptTemplate.from_messages([
            ("system", """Evalúa si el contexto proporcionado contiene información relevante para responder la pregunta.

Responde SOLO con "SI" o "NO".

- SI: El contexto contiene información directa o indirectamente relacionada que ayuda a responder
- NO: El contexto no tiene relación con la pregunta o está vacío

Pregunta: {question}

Contexto: {context}"""),
            ("human", "¿El contexto es relevante? Responde solo SI o NO:")
        ])

    def _build_graph(self) -> StateGraph:
        """Construye el grafo de flujo RAG con LangGraph"""

        # Definir el grafo
        workflow = StateGraph(RAGState)

        # Nodos
        workflow.add_node("retrieve", self._retrieve_context)
        workflow.add_node("evaluate_relevance", self._evaluate_relevance)
        workflow.add_node("generate_answer", self._generate_answer)
        workflow.add_node("no_info_response", self._no_info_response)

        # Edges condicionales
        workflow.set_entry_point("retrieve")

        workflow.add_edge("retrieve", "evaluate_relevance")

        workflow.add_conditional_edges(
            "evaluate_relevance",
            lambda state: "answer" if state["has_context"] else "no_info",
            {
                "answer": "generate_answer",
                "no_info": "no_info_response"
            }
        )

        workflow.add_edge("generate_answer", END)
        workflow.add_edge("no_info_response", END)

        return workflow.compile()

    def _retrieve_context(self, state: RAGState) -> RAGState:
        """Recupera contexto relevante desde Qdrant"""

        question = state["question"]

        # Retrieval
        docs = self.retriever.get_relevant_documents(question)

        # Extraer contenido y metadata
        context = [doc.page_content for doc in docs]
        sources = [
            {
                "source": doc.metadata.get("source", "Unknown"),
                "chunk_index": doc.metadata.get("chunk_index", 0),
                "relevance_score": getattr(doc, "score", None)
            }
            for doc in docs
        ]

        return {
            "context": context,
            "sources": sources,
            "has_context": len(context) > 0
        }

    def _evaluate_relevance(self, state: RAGState) -> RAGState:
        """Evalúa si el contexto recuperado es relevante"""

        if not state["context"]:
            return {"has_context": False}

        # Combinar contextos
        combined_context = "\n\n---\n\n".join(state["context"][:3])  # Primeros 3 chunks

        # Evaluar relevancia con LLM
        chain = self.relevance_prompt | self.llm | StrOutputParser()

        result = chain.invoke({
            "question": state["question"],
            "context": combined_context
        })

        is_relevant = "SI" in result.upper() or "SÍ" in result.upper()

        return {"has_context": is_relevant}

    def _generate_answer(self, state: RAGState) -> RAGState:
        """Genera respuesta basada en el contexto recuperado"""

        # Formatear contexto
        formatted_context = "\n\n---\n\n".join(
            [f"Fragmento {i+1}:\n{ctx}"
             for i, ctx in enumerate(state["context"])]
        )

        # Generar respuesta
        chain = self.rag_prompt | self.llm | StrOutputParser()

        answer = chain.invoke({
            "context": formatted_context,
            "question": state["question"]
        })

        # Añadir fuentes con detalles si la respuesta es válida
        if "No tengo información suficiente" not in answer:
            # Agrupar por fuente para eliminar duplicados
            sources_by_doc = {}
            for src in state["sources"][:5]:
                source_name = src['source']
                chunk_idx = src['chunk_index']
                if source_name not in sources_by_doc:
                    sources_by_doc[source_name] = []
                sources_by_doc[source_name].append(chunk_idx)

            # Construir texto de fuentes sin duplicados
            sources_text = "\n\n---\n\n**📚 Fuentes consultadas:**\n"
            for i, (source_name, chunks) in enumerate(sources_by_doc.items(), 1):
                chunks_str = ", ".join([f"#{c}" for c in sorted(set(chunks))])
                sources_text += f"\n{i}. **{source_name}** (Chunks: {chunks_str})"
            answer += sources_text

        return {"final_answer": answer}

    def _no_info_response(self, state: RAGState) -> RAGState:
        """Genera respuesta cuando no hay contexto relevante"""

        answer = (
            "No tengo información suficiente para responder esa pregunta con precisión. "
            "Mi conocimiento se limita a los documentos sobre diabetes tipo 1 y tipo 2 "
            "que he sido entrenado a consultar."
        )

        return {"final_answer": answer}

    def query(self, question: str) -> str:
        """
        Procesa una consulta y retorna la respuesta

        Args:
            question: Pregunta del usuario

        Returns:
            Respuesta generada por el sistema RAG
        """

        initial_state = {
            "messages": [],
            "question": question,
            "context": [],
            "has_context": False,
            "sources": [],
            "final_answer": ""
        }

        # Ejecutar el grafo
        final_state = self.app.invoke(initial_state)

        return final_state["final_answer"]

    def query_with_details(self, question: str) -> Dict:
        """
        Procesa una consulta y retorna respuesta con detalles

        Args:
            question: Pregunta del usuario

        Returns:
            Dict con answer, sources, context, etc.
        """

        initial_state = {
            "messages": [],
            "question": question,
            "context": [],
            "has_context": False,
            "sources": [],
            "final_answer": ""
        }

        final_state = self.app.invoke(initial_state)

        return {
            "question": question,
            "answer": final_state["final_answer"],
            "sources": final_state["sources"],
            "context_found": final_state["has_context"],
            "num_sources": len(final_state["sources"])
        }


# Función helper para crear instancia
def create_rag_system() -> DiabetesRAGSystem:
    """Factory function para crear el sistema RAG"""
    return DiabetesRAGSystem()
