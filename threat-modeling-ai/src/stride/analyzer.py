"""
STRIDE Analyzer
Performs threat analysis on detected architecture components
"""

from typing import List, Dict, Any
from .knowledge_base import (
    get_threats_for_component,
    get_countermeasures,
    get_impact_priority,
    STRIDE_CATEGORIES
)


class STRIDEAnalyzer:
    """
    Analyzes architecture components and identifies STRIDE threats
    """

    def __init__(self):
        """Initialize the STRIDE analyzer"""
        self.component_threats = {}
        self.total_threats = 0

    def analyze(self, detections: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Perform STRIDE analysis on detected components

        Args:
            detections: List of detected components with type, bbox, confidence

        Returns:
            Dictionary with complete threat analysis
        """
        analysis_results = {
            "components": [],
            "summary": {
                "total_components": len(detections),
                "total_threats": 0,
                "by_category": {category: 0 for category in STRIDE_CATEGORIES},
                "by_impact": {"Crítico": 0, "Alto": 0, "Médio": 0, "Baixo": 0}
            }
        }

        # Analyze each detected component
        for idx, detection in enumerate(detections):
            component_type = detection.get("class_name", "unknown")
            confidence = detection.get("confidence", 0)

            component_analysis = {
                "id": idx,
                "type": component_type,
                "confidence": confidence,
                "threats": self._analyze_component(component_type)
            }

            analysis_results["components"].append(component_analysis)

            # Update summary statistics
            for category, threats in component_analysis["threats"].items():
                analysis_results["summary"]["by_category"][category] += len(threats)
                analysis_results["summary"]["total_threats"] += len(threats)

                for threat in threats:
                    impact = threat.get("impact", "Baixo")
                    analysis_results["summary"]["by_impact"][impact] = \
                        analysis_results["summary"]["by_impact"].get(impact, 0) + 1

        return analysis_results

    def _analyze_component(self, component_type: str) -> Dict[str, List[Dict]]:
        """
        Analyze a single component for STRIDE threats

        Args:
            component_type: Type of component (user, database, etc.)

        Returns:
            Dictionary of threats by STRIDE category
        """
        threats = get_threats_for_component(component_type)

        # Enrich threats with countermeasures
        enriched_threats = {}
        for category, threat_list in threats.items():
            enriched_list = []
            for threat in threat_list:
                enriched_threat = threat.copy()
                enriched_threat["countermeasures"] = get_countermeasures(
                    threat["threat"]
                )
                enriched_threat["priority"] = get_impact_priority(threat["impact"])
                enriched_list.append(enriched_threat)

            # Sort by priority (highest first)
            enriched_list.sort(key=lambda x: x["priority"], reverse=True)
            enriched_threats[category] = enriched_list

        return enriched_threats

    def generate_threat_matrix(self, analysis: Dict[str, Any]) -> List[List[str]]:
        """
        Generate a matrix of components vs STRIDE categories

        Args:
            analysis: Complete analysis results

        Returns:
            2D matrix for visualization
        """
        components = analysis["components"]

        # Header row
        matrix = [["Component"] + STRIDE_CATEGORIES]

        # Data rows
        for component in components:
            row = [f"{component['type']} (#{component['id']})"]
            for category in STRIDE_CATEGORIES:
                threat_count = len(component["threats"].get(category, []))
                row.append(str(threat_count) if threat_count > 0 else "-")
            matrix.append(row)

        return matrix

    def get_prioritized_threats(self, analysis: Dict[str, Any],
                                 min_impact: str = "Médio") -> List[Dict]:
        """
        Get all threats above a certain impact level, sorted by priority

        Args:
            analysis: Complete analysis results
            min_impact: Minimum impact level (Crítico, Alto, Médio, Baixo)

        Returns:
            List of prioritized threats
        """
        min_priority = get_impact_priority(min_impact)
        all_threats = []

        for component in analysis["components"]:
            for category, threats in component["threats"].items():
                for threat in threats:
                    if threat["priority"] >= min_priority:
                        threat_entry = {
                            "component_id": component["id"],
                            "component_type": component["type"],
                            "category": category,
                            **threat
                        }
                        all_threats.append(threat_entry)

        # Sort by priority
        all_threats.sort(key=lambda x: x["priority"], reverse=True)
        return all_threats

    def get_statistics(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate detailed statistics from analysis

        Args:
            analysis: Complete analysis results

        Returns:
            Statistics dictionary
        """
        summary = analysis["summary"]

        # Calculate percentages
        total = summary["total_threats"]
        if total > 0:
            category_percentages = {
                cat: (count / total * 100)
                for cat, count in summary["by_category"].items()
            }
        else:
            category_percentages = {cat: 0 for cat in STRIDE_CATEGORIES}

        # Most vulnerable components
        components = analysis["components"]
        component_threat_counts = [
            {
                "type": c["type"],
                "id": c["id"],
                "threat_count": sum(len(threats) for threats in c["threats"].values())
            }
            for c in components
        ]
        component_threat_counts.sort(key=lambda x: x["threat_count"], reverse=True)

        return {
            "total_threats": total,
            "category_distribution": summary["by_category"],
            "category_percentages": category_percentages,
            "impact_distribution": summary["by_impact"],
            "most_vulnerable_components": component_threat_counts[:5],
            "average_threats_per_component": total / len(components) if components else 0
        }
