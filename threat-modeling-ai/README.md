# Threat Modeling com IA - Hackathon FIAP

Sistema de análise automática de ameaças em diagramas de arquitetura usando STRIDE.

**Por**: Janaina Santos - SRE @ iFood
**Hackathon**: FIAP Fase 5 - Modelagem de Ameaças com IA

## O que faz?

Pega um diagrama de arquitetura (imagem) e gera um relatório de ameaças STRIDE automaticamente.

Basicamente:
1. Detecta componentes no diagrama (DB, API, servidores, etc)
2. Mapeia ameaças STRIDE pra cada componente
3. Gera relatório HTML com as vulnerabilidades e como resolver

## Como usar

### Instalar dependências

```bash
pip install -r requirements.txt
```

### Testar com as arquiteturas do hackathon

```bash
# Arquitetura AWS
python3 test_hackathon.py --architecture 1

# Arquitetura Azure
python3 test_hackathon.py --architecture 2
```

Os relatórios ficam em `outputs/hackathon_1/` e `outputs/hackathon_2/`

## Estrutura do projeto

```
threat-modeling-ai/
├── src/
│   ├── stride/           # Base de conhecimento STRIDE
│   │   ├── knowledge_base.py  # Ameaças mapeadas (principal)
│   │   └── analyzer.py        # Análise dos componentes
│   ├── report/
│   │   └── generator.py  # Gera o HTML
│   └── detection/
│       └── detector.py   # Detector de componentes (YOLOv8)
├── test_hackathon.py     # Script de teste
└── outputs/              # Relatórios gerados
```

## Tecnologias

- **Python 3.8+**
- **YOLOv8** (Ultralytics) - detecção de objetos
- **STRIDE** - metodologia da Microsoft pra threat modeling

## Metodologia STRIDE

- **S**poofing - Falsificação de identidade
- **T**ampering - Adulteração de dados
- **R**epudiation - Repúdio de ações
- **I**nformation Disclosure - Vazamento de dados
- **D**enial of Service - Negação de serviço
- **E**levation of Privilege - Escalação de privilégios

## Componentes Detectados

O sistema reconhece 10 tipos de componentes:

- `user` - Usuários/clientes
- `web_server` - Servidores web (nginx, apache)
- `api_gateway` - Gateway de API
- `app_server` - Servidores de aplicação
- `database` - Bancos de dados (SQL, NoSQL)
- `cache` - Cache (Redis, Memcached)
- `storage` - Storage (S3, blob storage)
- `load_balancer` - Load balancers
- `firewall` - Firewalls/WAF
- `auth_service` - Serviços de autenticação

## Resultados

Com a Arquitetura 1 (AWS):
- 14 componentes detectados
- 123 ameaças identificadas
- Relatório de 319 KB

Com a Arquitetura 2 (Azure):
- 9 componentes detectados
- 68 ameaças identificadas
- Relatório de 168 KB

## Limitações atuais

- Componentes são simulados (não tem detecção visual real ainda)
- Base de conhecimento focada em casos que já vi na prática
- Algumas categorias STRIDE ainda precisam ser expandidas (ver TODOs no código)

## Próximos passos

Se tivesse mais tempo eu faria:

1. Treinar modelo customizado com dataset anotado de arquiteturas reais
2. Adicionar mais casos de uso na base de conhecimento
3. Integrar com APIs de CVE (NVD, Snyk) pra vulnerabilidades específicas
4. Dashboard web ao invés de CLI

## Referências

- [Microsoft STRIDE](https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats)
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [YOLOv8 Docs](https://docs.ultralytics.com/)

## Licença

MIT - use como quiser

---

**Dúvidas?** Janaina Santos
