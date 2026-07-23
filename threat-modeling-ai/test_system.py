#!/usr/bin/env python3
"""
Script de teste simplificado - Gera relatório STRIDE sem detecção de objetos
Simula componentes detectados para validar o pipeline completo
"""

import sys
import os
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from stride.analyzer import STRIDEAnalyzer
from stride.knowledge_base import get_threats_for_component
from report.generator import ReportGenerator

def create_sample_detections():
    """
    Simula componentes detectados em uma arquitetura típica
    """
    return [
        {
            'class_id': 0,
            'class_name': 'user',
            'confidence': 0.95,
            'bbox': [50, 150, 200, 250]
        },
        {
            'class_id': 1,
            'class_name': 'web_server',
            'confidence': 0.92,
            'bbox': [650, 100, 800, 200]
        },
        {
            'class_id': 2,
            'class_name': 'api_gateway',
            'confidence': 0.88,
            'bbox': [350, 150, 500, 250]
        },
        {
            'class_id': 4,
            'class_name': 'database',
            'confidence': 0.96,
            'bbox': [950, 150, 1100, 300]
        },
        {
            'class_id': 7,
            'class_name': 'load_balancer',
            'confidence': 0.90,
            'bbox': [350, 150, 500, 250]
        }
    ]

def main():
    print("=" * 80)
    print("🛡️  THREAT MODELING AI - TESTE COMPLETO DO SISTEMA")
    print("=" * 80)
    print()

    # Verificar se imagem existe
    image_path = "data/test/sample_architecture.png"
    if not os.path.exists(image_path):
        print(f"❌ Imagem não encontrada: {image_path}")
        return

    print(f"📸 Imagem de entrada: {image_path}")
    print()

    # Passo 1: Simular detecção de componentes
    print("━" * 80)
    print("PASSO 1: DETECÇÃO DE COMPONENTES")
    print("━" * 80)
    print()
    print("⚠️  Usando componentes simulados (modelo real requer dependências)")
    print()

    detections = create_sample_detections()

    print(f"✅ Componentes detectados: {len(detections)}")
    for i, det in enumerate(detections, 1):
        print(f"   {i}. {det['class_name']:15s} (confiança: {det['confidence']:.2%})")
    print()

    # Passo 2: Análise STRIDE
    print("━" * 80)
    print("PASSO 2: ANÁLISE STRIDE")
    print("━" * 80)
    print()

    analyzer = STRIDEAnalyzer()
    analysis = analyzer.analyze(detections)

    print(f"✅ Análise STRIDE completa:")
    print(f"   • Total de ameaças identificadas: {analysis['summary']['total_threats']}")
    print()
    print("   Distribuição por categoria:")
    for category, count in analysis['summary']['by_category'].items():
        print(f"      - {category:25s}: {count:3d} ameaças")
    print()
    print("   Distribuição por impacto:")
    for impact, count in analysis['summary']['by_impact'].items():
        print(f"      - {impact:10s}: {count:3d} ameaças")
    print()

    # Passo 3: Geração de relatório
    print("━" * 80)
    print("PASSO 3: GERAÇÃO DE RELATÓRIO")
    print("━" * 80)
    print()

    output_dir = "outputs/test_report"
    os.makedirs(output_dir, exist_ok=True)

    # Criar imagem anotada (cópia da original por enquanto)
    import shutil
    annotated_path = os.path.join(output_dir, "detections.png")
    shutil.copy(image_path, annotated_path)

    generator = ReportGenerator()
    report_path = generator.generate(
        image_path=image_path,
        annotated_image_path=annotated_path,
        detections=detections,
        stride_analysis=analysis,
        output_dir=output_dir,
        architecture_name="Sample Architecture - Test Report"
    )

    print(f"✅ Relatório gerado com sucesso!")
    print()
    print(f"📄 Arquivos criados:")
    print(f"   • Relatório HTML: {output_dir}/stride_report.html")
    print(f"   • Dados JSON:     {output_dir}/analysis_data.json")
    print(f"   • Imagem anotada: {output_dir}/detections.png")
    print()

    # Verificar arquivos gerados
    html_path = os.path.join(output_dir, "stride_report.html")
    json_path = os.path.join(output_dir, "analysis_data.json")

    if os.path.exists(html_path):
        file_size = os.path.getsize(html_path) / 1024
        print(f"   ✅ HTML: {file_size:.1f} KB")

    if os.path.exists(json_path):
        file_size = os.path.getsize(json_path) / 1024
        print(f"   ✅ JSON: {file_size:.1f} KB")

    print()
    print("━" * 80)
    print("✅ TESTE COMPLETO - PIPELINE FUNCIONANDO!")
    print("━" * 80)
    print()
    print("📊 Resumo:")
    print(f"   • {len(detections)} componentes detectados")
    print(f"   • {analysis['summary']['total_threats']} ameaças identificadas")
    print(f"   • Relatório HTML gerado com sucesso")
    print()
    print("🌐 Para ver o relatório, abra no navegador:")
    print(f"   file://{os.path.abspath(html_path)}")
    print()
    print("💡 Próximos passos:")
    print("   1. Abra o relatório HTML no navegador")
    print("   2. Revise as ameaças identificadas")
    print("   3. Implemente as contramedidas sugeridas")
    print()

if __name__ == "__main__":
    main()
