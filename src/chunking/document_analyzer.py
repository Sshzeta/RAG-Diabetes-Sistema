"""
Módulo para análisis de documentos y determinación de estrategia de chunking
Analiza el contenido, estructura y características del documento para
optimizar la estrategia de chunking.
"""

from typing import Dict, List, Tuple
from pathlib import Path
import re


class DocumentAnalyzer:
    """Analiza documentos para determinar la mejor estrategia de chunking"""

    def __init__(self, document_path: Path = None, content: str = None, file_name: str = None):
        self.document_path = document_path
        self.file_name = file_name or (document_path.name if document_path else "unknown")
        if content is not None:
            self.content = content
        elif document_path is not None:
            self.content = self._load_document()
        else:
            raise ValueError("Debe proporcionar document_path o content")

    def _load_document(self) -> str:
        """Carga el contenido del documento"""
        return self.document_path.read_text(encoding='utf-8')

    def analyze(self) -> Dict:
        """
        Analiza el documento y retorna características clave

        Returns:
            Dict con análisis del documento incluyendo:
            - tipo de estructura (guía médica, artículo, manual)
            - longitud total
            - número de secciones
            - presencia de listas
            - nivel de jerarquía
            - densidad de información
        """
        analysis = {
            "file_name": self.file_name,
            "total_length": len(self.content),
            "total_words": len(self.content.split()),
            "total_lines": len(self.content.split('\n')),
            "structure_type": self._detect_structure_type(),
            "has_sections": self._has_sections(),
            "section_count": self._count_sections(),
            "has_numbered_lists": self._has_numbered_lists(),
            "has_bullet_lists": self._has_bullet_lists(),
            "hierarchy_levels": self._detect_hierarchy_levels(),
            "avg_paragraph_length": self._calculate_avg_paragraph_length(),
            "recommended_chunk_size": None,
            "recommended_overlap": None,
            "chunking_strategy": None
        }

        # Determinar estrategia basada en análisis
        strategy = self._recommend_strategy(analysis)
        analysis.update(strategy)

        return analysis

    def _detect_structure_type(self) -> str:
        """Detecta el tipo de estructura del documento"""
        content_lower = self.content.lower()

        # Indicadores de guía médica/clínica
        medical_keywords = [
            'tratamiento', 'diagnóstico', 'síntomas', 'complicaciones',
            'paciente', 'terapia', 'medicamento', 'ada', 'guidelines'
        ]
        medical_count = sum(1 for keyword in medical_keywords if keyword in content_lower)

        # Indicadores de artículo científico
        scientific_keywords = [
            'estudio', 'investigación', 'metodología', 'resultados',
            'conclusión', 'abstract', 'referencias'
        ]
        scientific_count = sum(1 for keyword in scientific_keywords if keyword in content_lower)

        if medical_count >= 5:
            return "guía_médica"
        elif scientific_count >= 4:
            return "artículo_científico"
        else:
            return "documento_informativo"

    def _has_sections(self) -> bool:
        """Detecta si el documento tiene secciones claramente definidas"""
        # Busca patrones de encabezados
        section_patterns = [
            r'^#{1,6}\s+.+$',  # Markdown headers
            r'^[0-9]+\.\s+[A-Z\u00C0-\u017F]{3,}',  # "1. TÍTULO"
            r'^={4,}$',  # Separadores con =
            r'^\d+\.\d+\s+[A-ZÁ-Ú]'  # "1.1 Título"
        ]

        for pattern in section_patterns:
            if re.search(pattern, self.content, re.MULTILINE):
                return True
        return False

    def _count_sections(self) -> int:
        """Cuenta el número de secciones en el documento"""
        # Patrón para detectar secciones principales
        section_pattern = r'^(#{1,3}\s+.+|[0-9]+\.\s+[A-Z\u00C0-\u017F]{3,}|={10,})'
        sections = re.findall(section_pattern, self.content, re.MULTILINE)
        return len(sections)

    def _has_numbered_lists(self) -> bool:
        """Detecta presencia de listas numeradas"""
        pattern = r'^\s*[0-9]+[\.\)]\s+'
        return bool(re.search(pattern, self.content, re.MULTILINE))

    def _has_bullet_lists(self) -> bool:
        """Detecta presencia de listas con viñetas"""
        pattern = r'^\s*[-*•]\s+'
        return bool(re.search(pattern, self.content, re.MULTILINE))

    def _detect_hierarchy_levels(self) -> int:
        """Detecta niveles de jerarquía en el documento"""
        levels = set()

        # Markdown headers
        markdown_headers = re.findall(r'^(#{1,6})\s+', self.content, re.MULTILINE)
        levels.update(len(h) for h in markdown_headers)

        # Numeración tipo 1., 1.1, 1.1.1
        numeric_headers = re.findall(r'^(\d+(?:\.\d+)*)\s+', self.content, re.MULTILINE)
        levels.update(len(h.split('.')) for h in numeric_headers)

        return len(levels) if levels else 1

    def _calculate_avg_paragraph_length(self) -> float:
        """Calcula la longitud promedio de los párrafos"""
        # Divide por líneas en blanco
        paragraphs = [p.strip() for p in self.content.split('\n\n') if p.strip()]
        if not paragraphs:
            return 0

        total_words = sum(len(p.split()) for p in paragraphs)
        return total_words / len(paragraphs)

    def _recommend_strategy(self, analysis: Dict) -> Dict:
        """
        Recomienda estrategia de chunking basada en análisis del documento

        Estrategia para documentos médicos/técnicos:
        - Chunk size mayor para mantener contexto médico completo
        - Overlap significativo para no perder relaciones entre conceptos
        - Priorizar mantener secciones completas cuando sea posible
        """
        strategy = {}

        structure_type = analysis['structure_type']
        avg_paragraph = analysis['avg_paragraph_length']
        has_sections = analysis['has_sections']

        # Guías médicas: requieren contexto amplio
        if structure_type == "guía_médica":
            if has_sections:
                # Chunking semántico con secciones completas cuando sea posible
                strategy['chunking_strategy'] = 'semantic_by_section'
                strategy['recommended_chunk_size'] = 1200  # Mayor para mantener contexto
                strategy['recommended_overlap'] = 250  # Overlap generoso
                strategy['reasoning'] = (
                    "Guía médica con secciones bien definidas. "
                    "Chunk size grande para mantener contexto clínico completo. "
                    "Overlap significativo para preservar relaciones entre síntomas, "
                    "diagnóstico y tratamiento."
                )
            else:
                strategy['chunking_strategy'] = 'semantic_general'
                strategy['recommended_chunk_size'] = 1000
                strategy['recommended_overlap'] = 200
                strategy['reasoning'] = (
                    "Guía médica sin estructura clara. "
                    "Chunking semántico general con tamaño moderado."
                )

        # Artículos científicos: balance entre precisión y contexto
        elif structure_type == "artículo_científico":
            strategy['chunking_strategy'] = 'semantic_by_topic'
            strategy['recommended_chunk_size'] = 900
            strategy['recommended_overlap'] = 150
            strategy['reasoning'] = (
                "Artículo científico. Chunk size mediano para capturar "
                "temas completos. Overlap moderado para mantener continuidad."
            )

        # Documentos informativos: más flexible
        else:
            strategy['chunking_strategy'] = 'semantic_general'
            strategy['recommended_chunk_size'] = 800
            strategy['recommended_overlap'] = 150
            strategy['reasoning'] = (
                "Documento informativo. Chunking semántico estándar."
            )

        # Ajuste basado en longitud promedio de párrafos
        if avg_paragraph > 100:
            # Párrafos largos: aumentar chunk size
            strategy['recommended_chunk_size'] = int(
                strategy['recommended_chunk_size'] * 1.2
            )
            strategy['reasoning'] += " Ajustado por párrafos extensos."

        return strategy

    def get_summary(self) -> str:
        """Retorna un resumen textual del análisis"""
        analysis = self.analyze()

        summary = f"""
=== ANÁLISIS DEL DOCUMENTO: {analysis['file_name']} ===

Estadísticas Básicas:
- Longitud total: {analysis['total_length']:,} caracteres
- Total palabras: {analysis['total_words']:,}
- Total líneas: {analysis['total_lines']:,}

Estructura:
- Tipo de estructura: {analysis['structure_type']}
- Tiene secciones: {'Sí' if analysis['has_sections'] else 'No'}
- Número de secciones: {analysis['section_count']}
- Niveles de jerarquía: {analysis['hierarchy_levels']}
- Listas numeradas: {'Sí' if analysis['has_numbered_lists'] else 'No'}
- Listas con viñetas: {'Sí' if analysis['has_bullet_lists'] else 'No'}
- Longitud promedio de párrafo: {analysis['avg_paragraph_length']:.1f} palabras

Estrategia Recomendada:
- Tipo de chunking: {analysis['chunking_strategy']}
- Tamaño de chunk: {analysis['recommended_chunk_size']} caracteres
- Overlap: {analysis['recommended_overlap']} caracteres
- Razón: {analysis['reasoning']}
"""
        return summary
