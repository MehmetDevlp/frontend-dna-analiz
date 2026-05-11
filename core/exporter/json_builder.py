import json
import aiofiles
import os
from models.schemas import DesignSystem, ComponentData, PageAnalysisResult
from core.utils.logger import logger
from typing import List

class JSONExporter:
    def __init__(self, output_dir: str = "output"):
        self.output_dir = output_dir
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            
    async def export(self, url: str, design_system: DesignSystem, components: List[ComponentData]):
        result = PageAnalysisResult(
            url=url,
            design_system=design_system,
            components=components
        )
        
        filename = "analysis_" + url.replace("https://", "").replace("http://", "").replace("/", "_") + ".json"
        filepath = os.path.join(self.output_dir, filename)
        
        async with aiofiles.open(filepath, mode='w', encoding='utf-8') as f:
            await f.write(result.model_dump_json(indent=2))
            
        logger.info(f"Data exported successfully to {filepath}")
