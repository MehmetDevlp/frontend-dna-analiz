from models.schemas import DesignSystem
import collections

class DesignTokenExtractor:
    def __init__(self, raw_data: dict):
        self.elements = raw_data.get('raw_elements', [])
        
    def extract_tokens(self) -> DesignSystem:
        colors = collections.Counter()
        bg_colors = collections.Counter()
        fonts = collections.Counter()
        
        for el in self.elements:
            styles = el.get('computed_styles', {})
            color = styles.get('color')
            bg = styles.get('backgroundColor')
            font = styles.get('fontFamily')
            
            if color and color != 'rgba(0, 0, 0, 0)':
                colors[color] += 1
            if bg and bg != 'rgba(0, 0, 0, 0)':
                bg_colors[bg] += 1
            if font:
                fonts[font] += 1
                
        # Get most common tokens
        primary_colors = [c[0] for c in colors.most_common(5)]
        primary_bgs = [c[0] for c in bg_colors.most_common(5)]
        primary_fonts = [c[0] for c in fonts.most_common(3)]
        
        return DesignSystem(
            colors={'text': primary_colors, 'background': primary_bgs},
            typography={'fonts': primary_fonts},
            spacing={},
            radius={},
            shadows={},
            animations={}
        )
