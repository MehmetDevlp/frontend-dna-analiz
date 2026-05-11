from bs4 import BeautifulSoup
from core.utils.logger import logger

class DOMAnalyzer:
    def __init__(self, page_state: dict):
        self.page_state = page_state
        self.html = page_state.get('html', '')
        self.elements = page_state.get('elements', [])
        
    async def extract(self) -> dict:
        logger.info("Parsing HTML tree...")
        soup = BeautifulSoup(self.html, 'lxml')
        
        # Clean script and style tags
        for script in soup(["script", "style"]):
            script.decompose()
            
        clean_html = soup.prettify()
        
        return {
            'clean_html': clean_html,
            'raw_elements': self.elements,
            'total_nodes': len(self.elements)
        }
