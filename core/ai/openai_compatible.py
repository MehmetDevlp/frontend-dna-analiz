import os
import json
from typing import Dict, Any, List
import re
from openai import AsyncOpenAI
from core.ai.base import AIProvider
from models.schemas import ComponentData
from core.utils.logger import logger

class OpenAICompatibleProvider(AIProvider):
    def __init__(self, provider_name: str, base_url: str, model_name: str, env_key: str, default_headers: Dict[str, str] = None):
        self.provider_name = provider_name
        self.model_name = model_name
        
        api_key = os.environ.get(env_key)
        # Ollama doesn't usually need an API key
        if not api_key:
            if provider_name.lower() == "ollama":
                api_key = "ollama"
            else:
                logger.warning(f"{env_key} not found in environment variables.")
                api_key = "dummy-key"
            
        kwargs = {
            "base_url": base_url,
            "api_key": api_key,
            "timeout": 60.0
        }
        if default_headers:
            kwargs["default_headers"] = default_headers
            
        self.client = AsyncOpenAI(**kwargs)

    async def classify_components(self, raw_data: Dict[str, Any], chunk_callback=None) -> List[ComponentData]:
        logger.info(f"Classifying components with {self.provider_name} ({self.model_name})...")
        
        # Snippet to prevent exceeding context window in this example
        simplified_html = raw_data.get('clean_html', '')[:10000]
        
        prompt = f"""
        Analyze the following HTML structure and identify the main UI components (e.g., Navbar, Hero, Footer, Product Card).
        Respond ONLY with a valid JSON array of objects. Each object MUST HAVE:
        - "id": a unique identifier string
        - "name": human readable name
        - "category": the component type
        - "html": the exact HTML snippet of this component from the provided structure
        - "css": a dictionary of important CSS classes or inferred inline styles (e.g. {{"display": "flex", "color": "white"}})
        
        HTML:
        {simplified_html}
        """
        
        try:
            logger.info("Sending request to OpenAI API...")
            response = await self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are an expert frontend developer and reverse engineer. You strictly return ONLY valid JSON array. No explanations."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                stream=True
            )
            
            logger.info("Receiving streaming response from OpenAI API...")
            text = ""
            async for chunk in response:
                content = chunk.choices[0].delta.content
                if content:
                    text += content
                    if chunk_callback:
                        chunk_callback(content)
                        
            text = text.strip()
            
            match = re.search(r'```(?:json)?\s*([\s\S]*?)```', text)
            if match:
                text = match.group(1).strip()
            else:
                start = text.find('[')
                end = text.rfind(']')
                if start != -1 and end != -1:
                    text = text[start:end+1]
                
            try:
                components_data = json.loads(text)
                if not isinstance(components_data, list):
                    components_data = [{"id": "error", "name": "Format Hatası", "category": "Error", "html": "JSON dizi değil.", "css": {}}]
            except Exception as parse_e:
                logger.error(f"JSON Parse Error: {parse_e}\nRaw Text: {text[:500]}")
                components_data = [{"id": "parse-error", "name": "Parse Hatası", "category": "Error", "html": str(parse_e), "css": {}}]
            
            components = []
            for item in components_data:
                # Ensure css is a dict
                css_data = item.get("css", {})
                if not isinstance(css_data, dict):
                    css_data = {"raw": str(css_data)}
                    
                components.append(ComponentData(
                    id=str(item.get("id", "unknown")),
                    name=str(item.get("name", "Unknown")),
                    category=str(item.get("category", "Unknown")),
                    html=str(item.get("html", "")),
                    css=css_data,
                    computed_styles={}
                ))
            logger.info(f"Successfully created {len(components)} ComponentData objects.")
            return components
        except Exception as e:
            logger.error(f"CRITICAL {self.provider_name} API error: {e}")
            return [{"id": "api-error", "name": "API Hatası", "category": "Error", "html": str(e), "css": {}, "computed_styles": {}}]

    async def generate_rebuild_prompt(self, analysis_result: Dict[str, Any]) -> str:
        logger.info(f"Generating rebuild prompt via {self.provider_name}...")
        return "Create a modern landing page with glassmorphism and smooth animations."
