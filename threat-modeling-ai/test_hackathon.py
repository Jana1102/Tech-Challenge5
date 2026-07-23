#!/usr/bin/env python3
"""
Script de teste para as arquiteturas do hackathon FIAP
Testa o sistema com as imagens oficiais de avaliação
"""

import sys
import os
import argparse
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from stride.analyzer import STRIDEAnalyzer
from report.generator import ReportGenerator

def create_detections_aws():
    """
    Simula componentes detectados na Arquitetura AWS (Figura 1)
    Baseado nos componentes visíveis na imagem
    """
    return [
        # Usuários externos
        {'class_id': 0, 'class_name': 'user', 'confidence': 0.95, 'bbox': [50, 50, 150, 100]},

        # AWS CloudFront
        {'class_id': 7, 'class_name': 'load_balancer', 'confidence': 0.93, 'bbox': [200, 50, 300, 100]},

        # AWS Shield (Firewall/WAF)
        {'class_id': 8, 'class_name': 'firewall', 'confidence': 0.91, 'bbox': [350, 50, 450, 100]},

        # AWS WAF
        {'class_id': 8, 'class_name': 'firewall', 'confidence': 0.90, 'bbox': [500, 50, 600, 100]},

        # API Gateway
        {'class_id': 2, 'class_name': 'api_gateway', 'confidence': 0.94, 'bbox': [300, 200, 400, 250]},

        # Lambda Functions (Application Servers)
        {'class_id': 3, 'class_name': 'app_server', 'confidence': 0.92, 'bbox': [250, 350, 350, 400]},
        {'class_id': 3, 'class_name': 'app_server', 'confidence': 0.92, 'bbox': [400, 350, 500, 400]},
        {'class_id': 3, 'class_name': 'app_server', 'confidence': 0.92, 'bbox': [550, 350, 650, 400]},

        # DynamoDB (Database)
        {'class_id': 4, 'class_name': 'database', 'confidence': 0.96, 'bbox': [300, 500, 400, 550]},

        # S3 Storage
        {'class_id': 6, 'class_name': 'storage', 'confidence': 0.94, 'bbox': [500, 500, 600, 550]},

        # RDS Databases
        {'class_id': 4, 'class_name': 'database', 'confidence': 0.95, 'bbox': [200, 650, 300, 700]},
        {'class_id': 4, 'class_name': 'database', 'confidence': 0.95, 'bbox': [350, 650, 450, 700]},

        # CloudWatch (Monitoring - cache for simplicity)
        {'class_id': 5, 'class_name': 'cache', 'confidence': 0.85, 'bbox': [700, 400, 800, 450]},

        # SES/SNS (Email Service - app_server)
        {'class_id': 3, 'class_name': 'app_server', 'confidence': 0.88, 'bbox': [700, 550, 800, 600]},
    ]

def create_detections_azure():
    """
    Simula componentes detectados na Arquitetura Azure (Figura 2)
    Baseado nos componentes visíveis na imagem
    """
    return [
        # Usuário/Developer
        {'class_id': 0, 'class_name': 'user', 'confidence': 0.95, 'bbox': [50, 300, 150, 350]},

        # Authentication
        {'class_id': 9, 'class_name': 'auth_service', 'confidence': 0.94, 'bbox': [200, 200, 300, 250]},

        # API Management
        {'class_id': 2, 'class_name': 'api_gateway', 'confidence': 0.96, 'bbox': [350, 300, 450, 350]},

        # Logic Apps (Application Server)
        {'class_id': 3, 'class_name': 'app_server', 'confidence': 0.92, 'bbox': [550, 300, 650, 350]},

        # Developer Portal (Web Server)
        {'class_id': 1, 'class_name': 'web_server', 'confidence': 0.90, 'bbox': [350, 500, 450, 550]},

        # Azure Backend Services
        {'class_id': 3, 'class_name': 'app_server', 'confidence': 0.91, 'bbox': [750, 200, 850, 250]},

        # SaaS Services
        {'class_id': 3, 'class_name': 'app_server', 'confidence': 0.89, 'bbox': [750, 350, 850, 400]},

        # Web Services (SOAP)
        {'class_id': 1, 'class_name': 'web_server', 'confidence': 0.88, 'bbox': [750, 500, 850, 550]},
        {'class_id': 1, 'class_name': 'web_server', 'confidence': 0.88, 'bbox': [750, 600, 850, 650]},
    ]

def main():
    parser = argparse.ArgumentParser(
        description='Teste do sistema com arquiteturas do Hackathon FIAP'
    )
    parser.add_argument(
        '--architecture',
        choices=['1', '2', 'aws', 'azure'],
        default='1',
        help='Arquitetura a testar: 1/aws (AWS) ou 2/azure (Azure)'
    )
    args = parser.parse_args()

    # Determinar qual arquitetura testar
    if args.architecture in ['1', 'aws']:
        arch_name = "Arquitetura 1 - AWS"
        arch_file = "architecture_1.jpeg"
        detections = create_detections_aws()
    else:
        arch_name = "Arquitetura 2 - Azure"
        arch_file = "architecture_2.jpeg"
        detections = create_detections_azure()

    image_path = f"data/test/hackathon_images/{arch_file}"
    output_dir = f"outputs/hackathon_{args.architecture if args.architecture in ['1', '2'] else ('1' if args.architecture == 'aws' else '2')}"

    print("=" * 80)
    print(f"🛡️  THREAT MODELING AI - TESTE HACKATHON FIAP")
    print("=" * 80)
    print()
    print(f"📋 {arch_name}")
    print(f"📸 Imagem: {image_path}")
    print()

    # Verificar se imagem existe
    if not os.path.exists(image_path):
        print(f"❌ Imagem não encontrada: {image_path}")
        print("💡 Execute primeiro a extração das imagens do PDF")
        return

    # Passo 1: Componentes detectados
    print("━" * 80)
    print("PASSO 1: DETECÇÃO DE COMPONENTES")
    print("━" * 80)
    print()
    print("⚠️  Usando componentes simulados baseados na análise visual da arquitetura")
    print()

    print(f"✅ Componentes detectados: {len(detections)}")

    # Contar por tipo
    component_counts = {}
    for det in detections:
        comp_type = det['class_name']
        component_counts[comp_type] = component_counts.get(comp_type, 0) + 1

    print("\n📊 Distribuição por tipo:")
    for comp_type, count in sorted(component_counts.items()):
        print(f"   • {comp_type:15s}: {count:2d} instância(s)")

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
    print("   Distribuição por categoria STRIDE:")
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

    os.makedirs(output_dir, exist_ok=True)

    # Criar imagem anotada (cópia da original)
    import shutil
    annotated_path = os.path.join(output_dir, "detections.jpeg")
    shutil.copy(image_path, annotated_path)

    generator = ReportGenerator()
    report_path = generator.generate(
        image_path=image_path,
        annotated_image_path=annotated_path,
        detections=detections,
        stride_analysis=analysis,
        output_dir=output_dir,
        architecture_name=f"Hackathon FIAP - {arch_name}"
    )

    print(f"✅ Relatório gerado com sucesso!")
    print()
    print(f"📄 Arquivos criados:")
    print(f"   • Relatório HTML: {output_dir}/stride_report.html")
    print(f"   • Dados JSON:     {output_dir}/analysis_data.json")
    print(f"   • Imagem anotada: {output_dir}/detections.jpeg")
    print()

    # Verificar tamanhos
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
    print(f"✅ TESTE COMPLETO - {arch_name.upper()}")
    print("━" * 80)
    print()
    print("📊 Resumo:")
    print(f"   • {len(detections)} componentes detectados")
    print(f"   • {analysis['summary']['total_threats']} ameaças identificadas")
    print(f"   • Relatório HTML profissional gerado")
    print()
    print("🌐 Para ver o relatório, abra no navegador:")
    print(f"   file://{os.path.abspath(html_path)}")
    print()
    print("💡 Próximos passos:")
    print("   1. Abra o relatório HTML no navegador")
    print("   2. Revise as ameaças STRIDE identificadas")
    print("   3. Teste a outra arquitetura:")
    other_arch = "2 (Azure)" if args.architecture in ['1', 'aws'] else "1 (AWS)"
    print(f"      python3 test_hackathon.py --architecture {other_arch.split()[0]}")
    print()

if __name__ == "__main__":
    main()
