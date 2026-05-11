from abc import ABC, abstractmethod
from typing import Dict, Any, List
from models.schemas import ComponentData

class AIProvider(ABC):
    @abstractmethod
    async def classify_components(self, raw_data: Dict[str, Any], chunk_callback=None) -> List[ComponentData]:
        pass
        
    @abstractmethod
    async def generate_rebuild_prompt(self, analysis_result: Dict[str, Any]) -> str:
        pass
