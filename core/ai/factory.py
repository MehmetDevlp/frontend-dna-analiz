import os
from core.ai.base import AIProvider
from core.ai.gemini import GeminiProvider
from core.ai.openai_compatible import OpenAICompatibleProvider
from core.utils.logger import logger
from models.schemas import ComponentData
from typing import Dict, Any, List

class MockAIProvider(AIProvider):
    async def classify_components(self, raw_data: Dict[str, Any]) -> List[ComponentData]:
        logger.info("Mocking AI Component Classification...")
        return [
            ComponentData(
                id="header-1",
                name="Main Navbar",
                category="Navbar",
                html="<nav>...</nav>",
                css={},
                computed_styles={}
            )
        ]
        
    async def generate_rebuild_prompt(self, analysis_result: Dict[str, Any]) -> str:
        return "Create a dark modern landing page..."

class AIFactory:
    @staticmethod
    def create(provider_name: str) -> AIProvider:
        provider = provider_name.lower()
        if provider == "gemini":
            return GeminiProvider()
        elif provider == "qwen":
            return OpenAICompatibleProvider(
                provider_name="Qwen",
                base_url="https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
                model_name="qwen-plus",
                env_key="QWEN_API_KEY"
            )
        elif provider == "deepseek":
            return OpenAICompatibleProvider(
                provider_name="DeepSeek",
                base_url="https://api.deepseek.com",
                model_name="deepseek-chat",
                env_key="DEEPSEEK_API_KEY"
            )
        elif provider == "openrouter":
            return OpenAICompatibleProvider(
                provider_name="OpenRouter",
                base_url="https://openrouter.ai/api/v1",
                model_name=os.environ.get("OPENROUTER_MODEL", "z-ai/glm-4.5-air:free"),
                env_key="OPENROUTER_API_KEY",
                default_headers={
                    "HTTP-Referer": "https://github.com/MehmetDevlp/css-ayiklayici",
                    "X-Title": "Frontend DNA Analyzer"
                }
            )
        elif provider == "ollama":
            return OpenAICompatibleProvider(
                provider_name="Ollama",
                base_url="http://localhost:11434/v1",
                model_name="llama3",
                env_key="OLLAMA_API_KEY"
            )
        
        logger.warning(f"Provider '{provider_name}' not found. Falling back to Mock.")
        return MockAIProvider()
