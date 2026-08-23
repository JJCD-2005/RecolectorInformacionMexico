"""
Colector de noticias usando RSS feeds - Velocidad y Veracidad
"""
import asyncio
import re
from datetime import datetime, timedelta, timezone
from typing import List, Dict
from xml.etree import ElementTree as ET

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from colectores.async_collector import AsyncCollector
from config.settings import Config


class NewsCollector:
    """Recolecta noticias de RSS feeds confiables"""
    
    def __init__(self):
        self.rss_feeds = Config.RSS_FEEDS
        self.max_age_hours = 24
    
    async def collect_from_rss(self, collector: AsyncCollector, feed_name: str, feed_config: dict) -> List[Dict]:
        """Recoleta noticias de un feed RSS"""
        url = feed_config["url"]
        confianza = feed_config["confianza"]
        
        xml_text = await collector.fetch_html(url)
        if not xml_text:
            return []
        
        return self._parse_rss(xml_text, feed_name, confianza)
    
    def _parse_rss(self, xml_text: str, source: str, base_confidence: float) -> List[Dict]:
        """Parsea RSS/Atom XML y extrae noticias"""
        news = []
        
        try:
            root = ET.fromstring(xml_text)
        except ET.ParseError:
            return []
        
        ns = {'atom': 'http://www.w3.org/2005/Atom'}
        
        items = root.findall('.//item')
        if not items:
            items = root.findall('.//atom:entry', ns)
        
        for item in items[:30]:
            entry = self._extract_entry(item, ns)
            if entry and entry.get("titulo"):
                entry["fuente"] = source
                entry["confianza"] = base_confidence
                news.append(entry)
        
        return news
    
    def _extract_entry(self, item, ns) -> Dict:
        """Extrae datos de un item RSS o Atom"""
        title = item.findtext('title') or item.findtext('atom:title', namespaces=ns) or ""
        link = item.findtext('link') or ""
        if not link:
            link_el = item.find('atom:link', ns)
            if link_el is not None:
                link = link_el.get('href', '')
        description = item.findtext('description') or item.findtext('atom:summary', namespaces=ns) or ""
        pub_date = item.findtext('pubDate') or item.findtext('atom:published', namespaces=ns) or ""
        
        titulo = self._clean_text(title)
        contenido = self._clean_text(description)
        
        if not titulo:
            return {}
        
        fecha_dt = self._parse_date(pub_date)
        
        return {
            "titulo": titulo,
            "contenido": contenido[:500],
            "url": link,
            "fecha": fecha_dt.isoformat() if fecha_dt else datetime.now().isoformat(),
            "_fecha_dt": fecha_dt,
        }
    
    def _clean_text(self, text: str) -> str:
        """Limpia CDATA, HTML tags y espacios extra"""
        text = re.sub(r'<!\[CDATA\[|\]\]>', '', text)
        text = re.sub(r'<[^>]+>', '', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def _parse_date(self, date_str: str) -> datetime:
        """Parsea fecha de RSS a datetime con timezone"""
        if not date_str:
            return datetime.now(timezone.utc)
        
        from email.utils import parsedate_to_datetime
        try:
            return parsedate_to_datetime(date_str)
        except:
            pass
        
        return datetime.now(timezone.utc)
    
    def _is_recent(self, fecha_dt: datetime, hours: int = 24) -> bool:
        """Verifica si la noticia es de las ultimas N horas"""
        if not fecha_dt:
            return True
        
        ahora = datetime.now(timezone.utc)
        
        # Si la fecha no tiene timezone, asumir UTC
        if fecha_dt.tzinfo is None:
            fecha_dt = fecha_dt.replace(tzinfo=timezone.utc)
        
        diferencia = ahora - fecha_dt
        return diferencia <= timedelta(hours=hours)
    
    async def collect_all(self) -> List[Dict]:
        """Recoleta de todos los RSS feeds configurados"""
        all_news = []
        async with AsyncCollector() as collector:
            tasks = []
            for feed_name, feed_config in self.rss_feeds.items():
                tasks.append(self.collect_from_rss(collector, feed_name, feed_config))
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            for result in results:
                if isinstance(result, list):
                    all_news.extend(result)
        
        # Filtrar solo noticias de las ultimas 24 horas
        recent_news = []
        for news in all_news:
            fecha_dt = news.pop("_fecha_dt", None)
            if self._is_recent(fecha_dt, self.max_age_hours):
                recent_news.append(news)
        
        return recent_news
