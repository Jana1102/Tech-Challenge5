"""STRIDE threat analysis module"""

from .analyzer import STRIDEAnalyzer
from .knowledge_base import get_threats_for_component, get_countermeasures

__all__ = ["STRIDEAnalyzer", "get_threats_for_component", "get_countermeasures"]
