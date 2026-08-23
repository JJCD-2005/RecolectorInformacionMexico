"""
Colector asíncrono de alta velocidad - Simplificado para uso personal
"""
import asyncio
import aiohttp
from typing import List, Dict, Optional

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config.settings import Config


class AsyncCollector:
    """Colector asíncrono con control de concurrencia y reintentos"""
    
    def __init__(self):
        self.semaphore = asyncio.Semaphore(Config.MAX_CONCURRENT_REQUESTS)
        self.session = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            headers=Config.DEFAULT_HEADERS,
            timeout=aiohttp.ClientTimeout(total=Config.REQUEST_TIMEOUT)
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def fetch_html(self, url: str) -> Optional[str]:
        """Fetch que retorna texto (HTML/XML)"""
        async with self.semaphore:
            for attempt in range(Config.RETRY_ATTEMPTS):
                try:
                    async with self.session.get(url) as response:
                        if response.status == 200:
                            return await response.text()
                except Exception:
                    if attempt < Config.RETRY_ATTEMPTS - 1:
                        await asyncio.sleep(Config.RETRY_DELAY * (attempt + 1))
            return None
    
    async def fetch_multiple(self, urls: List[str]) -> List[Optional[str]]:
        """Fetch concurrente de múltiples URLs"""
        tasks = [self.fetch_html(url) for url in urls]
        return await asyncio.gather(*tasks, return_exceptions=True)
