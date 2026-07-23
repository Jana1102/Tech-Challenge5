"""
Threat Modeling Report Generator
Creates HTML reports with STRIDE analysis results
"""

import os
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
import base64


class ReportGenerator:
    """
    Generates threat modeling reports in HTML format
    """

    def __init__(self):
        """Initialize report generator"""
        self.template = self._get_template()

    def generate(
        self,
        image_path: str,
        annotated_image_path: str,
        detections: list,
        stride_analysis: Dict[str, Any],
        output_dir: str,
        architecture_name: str = "Architecture Diagram"
    ) -> str:
        """
        Generate complete threat modeling report

        Args:
            image_path: Original architecture diagram
            annotated_image_path: Diagram with bounding boxes
            detections: List of detected components
            stride_analysis: STRIDE analysis results
            output_dir: Directory to save report
            architecture_name: Name of the architecture

        Returns:
            Path to generated HTML report
        """
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)

        # Prepare data for template
        data = {
            "architecture_name": architecture_name,
            "generation_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "annotated_image": self._encode_image(annotated_image_path),
            "detections": detections,
            "analysis": stride_analysis,
            "statistics": self._calculate_statistics(detections, stride_analysis)
        }

        # Generate HTML
        html_content = self._render_template(data)

        # Save report
        report_path = os.path.join(output_dir, "stride_report.html")
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(html_content)

        # Save JSON data
        json_path = os.path.join(output_dir, "analysis_data.json")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump({
                "detections": detections,
                "stride_analysis": stride_analysis
            }, f, indent=2)

        print(f"Report generated: {report_path}")
        print(f"Data saved: {json_path}")

        return report_path

    def _encode_image(self, image_path: str) -> str:
        """Encode image as base64 for embedding in HTML"""
        with open(image_path, "rb") as f:
            image_data = f.read()
        encoded = base64.b64encode(image_data).decode()
        return f"data:image/png;base64,{encoded}"

    def _calculate_statistics(self, detections: list, analysis: Dict) -> Dict:
        """Calculate summary statistics"""
        summary = analysis.get("summary", {})

        return {
            "total_components": len(detections),
            "total_threats": summary.get("total_threats", 0),
            "critical_threats": summary.get("by_impact", {}).get("Crítico", 0),
            "high_threats": summary.get("by_impact", {}).get("Alto", 0),
            "medium_threats": summary.get("by_impact", {}).get("Médio", 0),
            "low_threats": summary.get("by_impact", {}).get("Baixo", 0),
            "by_category": summary.get("by_category", {})
        }

    def _get_template(self) -> str:
        """Get HTML template"""
        return """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Relatório de Modelagem de Ameaças - {{ architecture_name }}</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f5f5f5;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }

        header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px 20px;
            text-align: center;
            border-radius: 8px;
            margin-bottom: 30px;
        }

        header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }

        header p {
            font-size: 1.1em;
            opacity: 0.9;
        }

        .section {
            background: white;
            padding: 30px;
            margin-bottom: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }

        h2 {
            color: #667eea;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #667eea;
        }

        h3 {
            color: #764ba2;
            margin-top: 25px;
            margin-bottom: 15px;
        }

        .architecture-image {
            width: 100%;
            max-width: 100%;
            height: auto;
            border: 1px solid #ddd;
            border-radius: 4px;
        }

        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }

        .stat-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
        }

        .stat-value {
            font-size: 3em;
            font-weight: bold;
            margin-bottom: 5px;
        }

        .stat-label {
            font-size: 0.9em;
            opacity: 0.9;
        }

        .component-card {
            background: #f9f9f9;
            padding: 20px;
            margin-bottom: 20px;
            border-radius: 8px;
            border-left: 4px solid #667eea;
        }

        .component-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }

        .component-type {
            font-size: 1.3em;
            font-weight: bold;
            color: #667eea;
        }

        .confidence-badge {
            background: #667eea;
            color: white;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.9em;
        }

        .threat-category {
            margin-bottom: 25px;
        }

        .threat-category-title {
            background: #764ba2;
            color: white;
            padding: 10px 15px;
            border-radius: 4px;
            margin-bottom: 10px;
            font-weight: bold;
        }

        .threat-item {
            background: white;
            padding: 15px;
            margin-bottom: 10px;
            border-radius: 4px;
            border-left: 3px solid #ffc107;
        }

        .threat-item.critical {
            border-left-color: #dc3545;
        }

        .threat-item.high {
            border-left-color: #ff6b6b;
        }

        .threat-item.medium {
            border-left-color: #ffc107;
        }

        .threat-item.low {
            border-left-color: #28a745;
        }

        .threat-title {
            font-weight: bold;
            margin-bottom: 5px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .impact-badge {
            padding: 3px 10px;
            border-radius: 12px;
            font-size: 0.85em;
            font-weight: bold;
        }

        .impact-critical {
            background: #dc3545;
            color: white;
        }

        .impact-high {
            background: #ff6b6b;
            color: white;
        }

        .impact-medium {
            background: #ffc107;
            color: #333;
        }

        .impact-low {
            background: #28a745;
            color: white;
        }

        .threat-description {
            color: #666;
            margin-bottom: 10px;
        }

        .countermeasures {
            margin-top: 10px;
        }

        .countermeasures-title {
            font-weight: bold;
            color: #28a745;
            margin-bottom: 5px;
        }

        .countermeasures ul {
            margin-left: 20px;
        }

        .countermeasures li {
            margin-bottom: 3px;
            color: #555;
        }

        .summary-table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }

        .summary-table th,
        .summary-table td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }

        .summary-table th {
            background: #667eea;
            color: white;
            font-weight: bold;
        }

        .summary-table tr:hover {
            background: #f5f5f5;
        }

        .recommendations {
            background: #e8f5e9;
            padding: 20px;
            border-radius: 8px;
            border-left: 4px solid #28a745;
        }

        .recommendations h3 {
            color: #28a745;
        }

        .recommendations ul {
            margin-left: 20px;
            margin-top: 10px;
        }

        .recommendations li {
            margin-bottom: 8px;
        }

        footer {
            text-align: center;
            padding: 20px;
            color: #666;
            font-size: 0.9em;
        }

        @media print {
            body {
                background: white;
            }
            .section {
                box-shadow: none;
                page-break-inside: avoid;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🛡️ Relatório de Modelagem de Ameaças</h1>
            <p>{{ architecture_name }}</p>
            <p>Gerado em: {{ generation_date }}</p>
        </header>

        <!-- Summary Statistics -->
        <div class="section">
            <h2>📊 Resumo Executivo</h2>
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-value">{{ statistics.total_components }}</div>
                    <div class="stat-label">Componentes</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{{ statistics.total_threats }}</div>
                    <div class="stat-label">Ameaças Identificadas</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{{ statistics.critical_threats }}</div>
                    <div class="stat-label">Críticas</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{{ statistics.high_threats }}</div>
                    <div class="stat-label">Altas</div>
                </div>
            </div>
        </div>

        <!-- Architecture Diagram -->
        <div class="section">
            <h2>🏗️ Arquitetura Analisada</h2>
            <img src="{{ annotated_image }}" alt="Architecture Diagram" class="architecture-image">
        </div>

        <!-- Components Identified -->
        <div class="section">
            <h2>🔍 Componentes Identificados</h2>
            <table class="summary-table">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Tipo de Componente</th>
                        <th>Confiança</th>
                        <th>Ameaças</th>
                    </tr>
                </thead>
                <tbody>
                    {% for component in analysis.components %}
                    <tr>
                        <td>#{{ component.id }}</td>
                        <td>{{ component.type }}</td>
                        <td>{{ "%.2f"|format(component.confidence * 100) }}%</td>
                        <td>{{ component.threats|sum_threats }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>

        <!-- STRIDE Analysis -->
        <div class="section">
            <h2>🎯 Análise STRIDE Detalhada</h2>

            {% for component in analysis.components %}
            <div class="component-card">
                <div class="component-header">
                    <span class="component-type">{{ component.type }} #{{ component.id }}</span>
                    <span class="confidence-badge">{{ "%.2f"|format(component.confidence * 100) }}% confiança</span>
                </div>

                {% for category, threats in component.threats.items() %}
                {% if threats %}
                <div class="threat-category">
                    <div class="threat-category-title">{{ category }}</div>

                    {% for threat in threats %}
                    <div class="threat-item {{ threat.impact|lower }}">
                        <div class="threat-title">
                            <span>{{ threat.threat }}</span>
                            <span class="impact-badge impact-{{ threat.impact|lower }}">
                                {{ threat.impact }}
                            </span>
                        </div>
                        <div class="threat-description">{{ threat.description }}</div>
                        <div class="countermeasures">
                            <div class="countermeasures-title">✅ Contramedidas Recomendadas:</div>
                            <ul>
                                {% for countermeasure in threat.countermeasures %}
                                <li>{{ countermeasure }}</li>
                                {% endfor %}
                            </ul>
                        </div>
                    </div>
                    {% endfor %}
                </div>
                {% endif %}
                {% endfor %}
            </div>
            {% endfor %}
        </div>

        <!-- Distribution by STRIDE Category -->
        <div class="section">
            <h2>📈 Distribuição por Categoria STRIDE</h2>
            <table class="summary-table">
                <thead>
                    <tr>
                        <th>Categoria</th>
                        <th>Quantidade</th>
                        <th>Percentual</th>
                    </tr>
                </thead>
                <tbody>
                    {% for category, count in statistics.by_category.items() %}
                    <tr>
                        <td>{{ category }}</td>
                        <td>{{ count }}</td>
                        <td>{{ "%.1f"|format((count / statistics.total_threats * 100) if statistics.total_threats > 0 else 0) }}%</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>

        <!-- Recommendations -->
        <div class="section">
            <div class="recommendations">
                <h3>💡 Recomendações Prioritárias</h3>
                <ul>
                    <li><strong>Ameaças Críticas:</strong> Devem ser tratadas imediatamente. Foque em vulnerabilidades de bancos de dados, serviços de autenticação e storage.</li>
                    <li><strong>Implementar Defense in Depth:</strong> Múltiplas camadas de segurança reduzem o risco de comprometimento completo.</li>
                    <li><strong>Princípio do Menor Privilégio:</strong> Garanta que cada componente tenha apenas as permissões necessárias.</li>
                    <li><strong>Monitoramento e Logging:</strong> Implemente logging centralizado e monitoramento de segurança em tempo real.</li>
                    <li><strong>Criptografia:</strong> Use criptografia em trânsito (TLS 1.3) e em repouso (AES-256) para dados sensíveis.</li>
                    <li><strong>Testes de Segurança:</strong> Realize pentests periódicos e análise de vulnerabilidades.</li>
                    <li><strong>Gestão de Patches:</strong> Mantenha todos os componentes atualizados com patches de segurança.</li>
                </ul>
            </div>
        </div>

        <footer>
            <p>Relatório gerado automaticamente por Threat Modeling AI</p>
            <p>Metodologia: STRIDE (Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege)</p>
        </footer>
    </div>
</body>
</html>
"""

    def _render_template(self, data: Dict[str, Any]) -> str:
        """Render HTML template with data"""
        template = self.template

        # Simple template replacement (in production, use Jinja2)
        template = template.replace("{{ architecture_name }}", data["architecture_name"])
        template = template.replace("{{ generation_date }}", data["generation_date"])
        template = template.replace("{{ annotated_image }}", data["annotated_image"])

        # Statistics
        stats = data["statistics"]
        template = template.replace("{{ statistics.total_components }}", str(stats["total_components"]))
        template = template.replace("{{ statistics.total_threats }}", str(stats["total_threats"]))
        template = template.replace("{{ statistics.critical_threats }}", str(stats["critical_threats"]))
        template = template.replace("{{ statistics.high_threats }}", str(stats["high_threats"]))

        # Build components table
        components_rows = ""
        for comp in data["analysis"]["components"]:
            threat_count = sum(len(threats) for threats in comp["threats"].values())
            components_rows += f"""
                <tr>
                    <td>#{comp["id"]}</td>
                    <td>{comp["type"]}</td>
                    <td>{comp["confidence"] * 100:.2f}%</td>
                    <td>{threat_count}</td>
                </tr>
            """

        template = template.replace("{% for component in analysis.components %}", "")
        template = template.replace("{% endfor %}", "")
        template = template.replace("""<tr>
                        <td>#{{ component.id }}</td>
                        <td>{{ component.type }}</td>
                        <td>{{ "%.2f"|format(component.confidence * 100) }}%</td>
                        <td>{{ component.threats|sum_threats }}</td>
                    </tr>""", components_rows)

        # Build STRIDE analysis
        stride_html = ""
        for comp in data["analysis"]["components"]:
            stride_html += f"""
            <div class="component-card">
                <div class="component-header">
                    <span class="component-type">{comp["type"]} #{comp["id"]}</span>
                    <span class="confidence-badge">{comp["confidence"] * 100:.2f}% confiança</span>
                </div>
            """

            for category, threats in comp["threats"].items():
                if threats:
                    stride_html += f'<div class="threat-category"><div class="threat-category-title">{category}</div>'

                    for threat in threats:
                        impact_class = threat["impact"].lower()
                        if impact_class == "crítico":
                            impact_class = "critical"
                        elif impact_class == "médio":
                            impact_class = "medium"

                        stride_html += f"""
                        <div class="threat-item {impact_class}">
                            <div class="threat-title">
                                <span>{threat["threat"]}</span>
                                <span class="impact-badge impact-{impact_class}">
                                    {threat["impact"]}
                                </span>
                            </div>
                            <div class="threat-description">{threat["description"]}</div>
                            <div class="countermeasures">
                                <div class="countermeasures-title">✅ Contramedidas Recomendadas:</div>
                                <ul>
                        """

                        for cm in threat["countermeasures"]:
                            stride_html += f"<li>{cm}</li>"

                        stride_html += """
                                </ul>
                            </div>
                        </div>
                        """

                    stride_html += "</div>"

            stride_html += "</div>"

        # Replace STRIDE section
        start_marker = """<div class="section">
            <h2>🎯 Análise STRIDE Detalhada</h2>"""
        end_marker = """</div>

        <!-- Distribution by STRIDE Category -->"""

        start_idx = template.find(start_marker)
        end_idx = template.find(end_marker)

        if start_idx != -1 and end_idx != -1:
            template = (
                template[:start_idx + len(start_marker)] +
                "\n" + stride_html + "\n" +
                template[end_idx:]
            )

        # Build category distribution table
        category_rows = ""
        total = stats["total_threats"]
        for category, count in stats["by_category"].items():
            percentage = (count / total * 100) if total > 0 else 0
            category_rows += f"""
                <tr>
                    <td>{category}</td>
                    <td>{count}</td>
                    <td>{percentage:.1f}%</td>
                </tr>
            """

        # Find and replace category table
        cat_table_start = template.find('<!-- Distribution by STRIDE Category -->')
        cat_tbody_start = template.find('<tbody>', cat_table_start)
        cat_tbody_end = template.find('</tbody>', cat_tbody_start)

        if cat_tbody_start != -1 and cat_tbody_end != -1:
            template = (
                template[:cat_tbody_start + 7] +
                category_rows +
                template[cat_tbody_end:]
            )

        # Clean up any remaining template tags
        template = template.replace("{% for category, count in statistics.by_category.items() %}", "")
        template = template.replace("{% if threats %}", "")
        template = template.replace("{% endif %}", "")

        return template
