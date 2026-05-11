from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any

class DesignSystem(BaseModel):
    colors: Dict[str, Any] = Field(default_factory=dict)
    typography: Dict[str, Any] = Field(default_factory=dict)
    spacing: Dict[str, Any] = Field(default_factory=dict)
    radius: Dict[str, Any] = Field(default_factory=dict)
    shadows: Dict[str, Any] = Field(default_factory=dict)
    animations: Dict[str, Any] = Field(default_factory=dict)

class ComponentData(BaseModel):
    id: str
    name: str
    category: str
    html: str
    css: Dict[str, str]
    computed_styles: Dict[str, str]
    interaction_patterns: List[str] = Field(default_factory=list)
    screenshot_path: Optional[str] = None

class PageAnalysisResult(BaseModel):
    url: str
    design_system: DesignSystem
    components: List[ComponentData] = Field(default_factory=list)
    responsive_patterns: Dict[str, Any] = Field(default_factory=dict)
    layout_patterns: List[Dict[str, Any]] = Field(default_factory=list)
    animations: List[Dict[str, Any]] = Field(default_factory=list)
