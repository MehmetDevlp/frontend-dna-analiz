import cssutils
import tinycss2
from core.utils.logger import logger

# Suppress cssutils warnings for cleaner output
cssutils.log.setLevel("CRITICAL")

class CSSExtractor:
    def __init__(self, raw_html: str):
        self.raw_html = raw_html
        
    def parse_inline_styles(self, style_string: str) -> dict:
        try:
            declarations = tinycss2.parse_declaration_list(style_string)
            styles = {}
            for decl in declarations:
                if decl.type == 'declaration':
                    styles[decl.name] = tinycss2.serialize(decl.value).strip()
            return styles
        except Exception as e:
            logger.error(f"CSS parsing error: {e}")
            return {}
            
    def analyze_tailwind_classes(self, class_string: str) -> list:
        if not class_string:
            return []
        return class_string.split()
