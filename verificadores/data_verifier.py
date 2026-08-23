"""
Módulo de verificación de datos para garantizar veracidad
"""
from typing import List, Dict, Tuple
from difflib import SequenceMatcher
import re
from datetime import datetime

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config.settings import Config


class DataVerifier:
    """Verifica la veracidad de datos mediante múltiples métodos"""
    
    def __init__(self):
        self.min_confidence = Config.MIN_SOURCE_CONFIDENCE
        self.min_sources = Config.CROSS_REFERENCE_MIN_SOURCES
    
    def calculate_similarity(self, text1: str, text2: str) -> float:
        """Calcula similitud entre dos textos"""
        return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()
    
    def cross_reference(self, news_list: List[Dict]) -> List[Dict]:
        """Cruza referencias para verificar veracidad"""
        verified = []
        
        for news in news_list:
            similar_count = 1
            total_confidence = news.get("confianza", 0.5)
            
            for other in news_list:
                if news["url"] != other["url"]:
                    similarity = self.calculate_similarity(
                        news["titulo"], other["titulo"]
                    )
                    if similarity > 0.6:
                        similar_count += 1
                        total_confidence += other.get("confianza", 0.5)
            
            if similar_count >= self.min_sources:
                news["verificado"] = True
                news["fuentes_cruzadas"] = similar_count
                news["confianza_final"] = min(total_confidence / similar_count, 1.0)
            else:
                news["verificado"] = False
                news["fuentes_cruzadas"] = similar_count
                news["confianza_final"] = total_confidence / max(similar_count, 1)
            
            # Integrar detección de patrones fake news
            news["riesgo_fake"] = self.detect_fake_patterns(news["titulo"])
            
            verified.append(news)
        
        return verified
    
    def validate_source(self, source_name: str) -> Tuple[bool, float]:
        """Valida si una fuente es confiable según su score"""
        feeds = Config.RSS_FEEDS
        if source_name in feeds:
            conf = feeds[source_name]["confianza"]
            return True, conf
        return False, 0.3
    
    def detect_fake_patterns(self, text: str) -> Dict:
        """Detecta patrones comunes de noticias falsas y clickbait"""
        red_flags = []
        
        # Clickbait urgencia falsa
        urgencia = [
            r"URGENTE",
            r"FLASH",
            r"breaking\s*news",
            r"ACABA DE PASAR",
            r"OCULTO POR LOS MEDIOS",
            r"LA NOTICIA QUE NO QUIEREN QUE VEAS",
            r"LA QUE NO TE ESPERABAS",
            r"TE PONGO LOS PIES",
        ]
        
        # Manipulacion emocional
        manipulacion = [
            r"NO CREER[IÍ]AS",
            r"NO VAS A CREER",
            r"TE VA A SORPRENDER",
            r"LO QUE SIGUE TE DEJARA SIN PALABRAS",
            r"IMPACTANTE",
            r"CONMOVEDOR",
            r"DESPERTO REACCIONES",
            r"HIZO LLORAR A TODOS",
        ]
        
        # Falsas promesas / engano
        engano = [
            r"COMPROBADO",
            r"EXCLUSIVO",
            r"EXPOSE TODO",
            r"LA PRUEBA DEFINITIVA",
            r"YA NO HAY DUDA",
            r"SE CONFIRMA",
            r"FUENTE OFICIAL",
            r"DOCUMENTO CONFIDENCIAL",
        ]
        
        # Urgencia para compartir
        compartir = [
            r"COMparte antes de que borren",
            r"COMPARTE ANTES DE QUE LO BORREN",
            r"DIFUNDE",
            r"ENVIAR A TODOS",
            r"NO DEJES DE COMPARTIR",
            r"MANDA ESTO A TUS CONTACTOS",
            r"WHATSAPP LO ESTA BORRANDO",
        ]
        
        # Suplementos / medicinas falsas
        suplementos = [
            r"MEDICO REVELA",
            r"EL DOCTOR NO TE CUENTA",
            r"REMEDIO CASERO",
            r"CURA MAGICA",
            r"SUPER ALIMENTO",
            r"DETOX",
            r"ADEREZAR",
            r"CIENCIA OCULTA",
        ]
        
        # Fraudes y estafas
        fraudes = [
            r"GANA DINERO FACIL",
            r"INGRESOS PASIVOS",
            r"INVERSION GARANTIZADA",
            r"DOBLE TU DINERO",
            r"OFERTA POR TIEMPO LIMITADO",
            r"ULTIMAS UNIDADES",
            r"GRATIS",
            r"REGALO",
        ]
        
        # politica sensacionalista
        politica = [
            r"SE VA A CAER",
            r"VA A RENUNCIAR",
            r"ESCOANDALO",
            r"FUERA",
            r"ASESINO",
            r"DICTADOR",
            r"TRAIDOR",
        ]
        
        categorias = {
            "Urgencia falsa": urgencia,
            "Manipulacion emocional": manipulacion,
            "Engano / falsas promesas": engano,
            "Urgencia para compartir": compartir,
            "Suplementos / medicinas": suplementos,
            "Fraudes / estafas": fraudes,
            "Politica sensacionalista": politica,
        }
        
        for categoria, patterns in categorias.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    red_flags.append(f"{categoria}: {pattern}")
        
        return {
            "sospechoso": len(red_flags) > 0,
            "indicadores": red_flags,
            "nivel_riesgo": min(len(red_flags) * 0.15, 1.0)
        }
