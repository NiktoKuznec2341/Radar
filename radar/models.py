from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Project:
    """Единая модель проекта GitHub."""

    name: str
    owner: str

    url: str

    stars: int
    language: str

    description: str

    homepage: Optional[str] = None

    topics: list[str] = field(default_factory=list)

    license: Optional[str] = None

    updated: Optional[str] = None

    trend_score: int = 0

    opportunity: str = ""

    ai_analysis: str = ""