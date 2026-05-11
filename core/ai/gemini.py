import google.generativeai as genai
import os
import json
from typing import Dict, Any, List
from core.ai.base import AIProvider
from models.schemas import ComponentData
from core.utils.logger import logger

class GeminiProvider(AIProvider):
    def __init__(self):
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            logger.warning("GEMINI_API_KEY not found in environment variables.")
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-pro')

    async def classify_components(self, raw_data: Dict[str, Any]) -> List[ComponentData]:
        logger.info("Classifying components with Gemini...")
        
        # Taking a snippet to prevent exceeding context window in this example
        simplified_html = raw_data.get('clean_html', '')[:10000]
        
        prompt = f"""
        Analyze the following HTML structure and identify the main UI components (e.g., Navbar, Hero, Footer, Card).
        Respond ONLY with a valid JSON array of objects, where each object has:
        - id: a unique identifier string
        - name: human readable name
        - category: the component type
        
        HTML:
        {simplified_html}
        """
        
        try:
            response = await self.model.generate_content_async(prompt)
            text = response.text.strip()
            
            if text.startswith("```json"):
                text = text[7:-3]
            elif text.startswith("```"):
                text = text[3:-3]
                
            components_data = json.loads(text)
            
            components = []
            for item in components_data:
                components.append(ComponentData(
                    id=item.get("id", "unknown"),
                    name=item.get("name", "Unknown"),
                    category=item.get("category", "Unknown"),
                    html="<extract_html_here>",
                    css={},
                    computed_styles={}
                ))
            return components
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            return []

    async def generate_rebuild_prompt(self, analysis_result: Dict[str, Any]) -> str:
        logger.info("Generating rebuild prompt...")
        return "Create a modern landing page with glassmorphism and smooth animations."
