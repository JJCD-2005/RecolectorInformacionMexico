"""
Configuración principal del Recolector de Información México
"""
import os
import sys
from pathlib import Path

# Detectar si es ejecutable o script
if getattr(sys, 'frozen', False):
    BASE_DIR = Path(sys.executable).parent
else:
    BASE_DIR = Path(__file__).resolve().parent.parent

class Config:
    # Configuración de rendimiento
    MAX_CONCURRENT_REQUESTS = 20
    REQUEST_TIMEOUT = 15
    RETRY_ATTEMPTS = 2
    RETRY_DELAY = 1
    
    # Configuración de caché
    CACHE_DIR = BASE_DIR / "datos" / "cache"
    CACHE_EXPIRY_HOURS = 6

    # Carpeta de reportes generados (junto al exe cuando es ejecutable)
    REPORTES_DIR = BASE_DIR / "Reportes_Carreteras"
    
    # Configuración de verificación
    MIN_SOURCE_CONFIDENCE = 0.6
    CROSS_REFERENCE_MIN_SOURCES = 2
    
    # Fuentes RSS - Glosario de busqueda del cliente (noticias solo de Mexico,
    # ultimas 24 horas). Los nombres entre %22...%22 son frases exactas.
    RSS_FEEDS = {
        "pinfra": {
            "url": "https://news.google.com/rss/search?q=Pinfra&hl=es-419&gl=MX&ceid=MX:es-419",
            "confianza": 0.7,
            "descripcion": "Pinfra (Promotora y Operadora de Infraestructura)"
        },
        "autopista_siglo_xxi": {
            "url": "https://news.google.com/rss/search?q=%22Autopista+Siglo+XXI%22&hl=es-419&gl=MX&ceid=MX:es-419",
            "confianza": 0.7,
            "descripcion": "Autopista Siglo XXI"
        },
        "autopista_monterrey_nuevo_laredo": {
            "url": "https://news.google.com/rss/search?q=%22Autopista+Monterrey+Nuevo+Laredo%22&hl=es-419&gl=MX&ceid=MX:es-419",
            "confianza": 0.7,
            "descripcion": "Autopista Monterrey - Nuevo Laredo"
        },
        "autopista_rumbo_nuevo_tamaulipas": {
            "url": "https://news.google.com/rss/search?q=%22Autopista+Rumbo+Nuevo%22+Tamaulipas&hl=es-419&gl=MX&ceid=MX:es-419",
            "confianza": 0.7,
            "descripcion": "Autopista Rumbo Nuevo, Tamaulipas"
        },
        "autopista_colima": {
            "url": "https://news.google.com/rss/search?q=%22Autopista+Colima%22&hl=es-419&gl=MX&ceid=MX:es-419",
            "confianza": 0.7,
            "descripcion": "Autopista Colima"
        },
        "autopista_mexico_toluca": {
            "url": "https://news.google.com/rss/search?q=%22Autopista+M%C3%A9xico+Toluca%22&hl=es-419&gl=MX&ceid=MX:es-419",
            "confianza": 0.7,
            "descripcion": "Autopista México - Toluca"
        },
        "autopista_tepic_guadalajara": {
            "url": "https://news.google.com/rss/search?q=%22Autopista+Tepic+Guadalajara%22&hl=es-419&gl=MX&ceid=MX:es-419",
            "confianza": 0.7,
            "descripcion": "Autopista Tepic - Guadalajara"
        },
        "autopista_tepic_mazatlan": {
            "url": "https://news.google.com/rss/search?q=%22Autopista+Tepic+Mazatl%C3%A1n%22&hl=es-419&gl=MX&ceid=MX:es-419",
            "confianza": 0.7,
            "descripcion": "Autopista Tepic - Mazatlán"
        },
        "autopista_mazatlan_culiacan": {
            "url": "https://news.google.com/rss/search?q=%22Autopista+Mazatl%C3%A1n+Culiac%C3%A1n%22&hl=es-419&gl=MX&ceid=MX:es-419",
            "confianza": 0.7,
            "descripcion": "Autopista Mazatlán - Culiacán"
        },
        "autopista_las_varas_vallarta": {
            "url": "https://news.google.com/rss/search?q=%22Autopista+Las+Varas+Vallarta%22&hl=es-419&gl=MX&ceid=MX:es-419",
            "confianza": 0.7,
            "descripcion": "Autopista Las Varas - Vallarta"
        },
        "inversion_carretera": {
            "url": "https://news.google.com/rss/search?q=M%C3%A9xico+%22Inversi%C3%B3n%22+Carretera&hl=es-419&gl=MX&ceid=MX:es-419",
            "confianza": 0.7,
            "descripcion": 'México "Inversión" Carretera'
        },
        "inversion_autopista": {
            "url": "https://news.google.com/rss/search?q=M%C3%A9xico+%22Inversi%C3%B3n%22+Autopista&hl=es-419&gl=MX&ceid=MX:es-419",
            "confianza": 0.7,
            "descripcion": 'México "Inversión" Autopista'
        },
        "construccion_carretera": {
            "url": "https://news.google.com/rss/search?q=M%C3%A9xico+%22Construcci%C3%B3n%22+Carretera&hl=es-419&gl=MX&ceid=MX:es-419",
            "confianza": 0.7,
            "descripcion": 'México "Construcción" Carretera'
        },
        "construccion_autopista": {
            "url": "https://news.google.com/rss/search?q=M%C3%A9xico+%22Construcci%C3%B3n%22+Autopista&hl=es-419&gl=MX&ceid=MX:es-419",
            "confianza": 0.7,
            "descripcion": 'México "Construcción" Autopista'
        },
        "bloqueo_carretera": {
            "url": "https://news.google.com/rss/search?q=M%C3%A9xico+%22Bloqueo%22+Carretera&hl=es-419&gl=MX&ceid=MX:es-419",
            "confianza": 0.6,
            "descripcion": 'México "Bloqueo" Carretera'
        },
        "sict_carretera": {
            "url": "https://news.google.com/rss/search?q=M%C3%A9xico+%22SICT%22+Carretera&hl=es-419&gl=MX&ceid=MX:es-419",
            "confianza": 0.8,
            "descripcion": 'México "SICT" Carretera'
        },
        "caseta_carretera": {
            "url": "https://news.google.com/rss/search?q=M%C3%A9xico+%22Caseta%22+Carretera&hl=es-419&gl=MX&ceid=MX:es-419",
            "confianza": 0.7,
            "descripcion": 'México "Caseta" Carretera'
        },
        "robo_carretera": {
            "url": "https://news.google.com/rss/search?q=M%C3%A9xico+%22Robo%22+Carretera&hl=es-419&gl=MX&ceid=MX:es-419",
            "confianza": 0.6,
            "descripcion": 'México "Robo" Carretera'
        },
        "asalto_carretera": {
            "url": "https://news.google.com/rss/search?q=M%C3%A9xico+%22Asalto%22+Carretera&hl=es-419&gl=MX&ceid=MX:es-419",
            "confianza": 0.6,
            "descripcion": 'México "Asalto" Carretera'
        },
    }
    
    # Headers para requests
    DEFAULT_HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept-Language": "es-MX,es;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }
    
    @classmethod
    def get_cache_path(cls):
        cls.CACHE_DIR.mkdir(parents=True, exist_ok=True)
        return cls.CACHE_DIR
