"""
Base de conhecimento STRIDE - Janaina Santos (iFood SRE)
Ameaças baseadas em casos reais que já vi em produção
TODO: adicionar mais casos de cache e storage quando tiver tempo
"""

# Categorias STRIDE (metodologia da Microsoft)
STRIDE_CATEGORIES = [
    "Spoofing",
    "Tampering",
    "Repudiation",
    "Information Disclosure",
    "Denial of Service",
    "Elevation of Privilege"
]

# Mapeamento de ameaças por componente
# Nota: Foquei mais nos componentes que uso no dia-a-dia (API, DB, servers)
STRIDE_THREATS = {
    "user": {
        "Spoofing": [
            {
                "threat": "Login sem MFA ou autenticação fraca",
                "impact": "Alto",
                "description": "Senha vazada já permite acesso total, vi isso acontecer 2x"
            }
        ],
        "Tampering": [
            {
                "threat": "Input malicioso do usuário",
                "impact": "Médio",
                "description": "Usuário pode tentar SQL injection, XSS, etc"
            }
        ],
        "Repudiation": [
            {
                "threat": "Falta de audit log de ações do usuário",
                "impact": "Médio",
                "description": "Quando algo quebra, ninguém sabe quem fez"
            }
        ],
        "Information Disclosure": [
            {
                "threat": "Dados sensíveis expostos na UI",
                "impact": "Médio",
                "description": "CPF, email, telefone aparecem sem máscara"
            }
        ],
        "Denial of Service": [
            {
                "threat": "Sem rate limit nas requisições",
                "impact": "Médio",
                "description": "Bot pode sobrecarregar fazendo milhares de requests"
            }
        ],
        "Elevation of Privilege": [
            {
                "threat": "IDOR - acesso a recursos de outros users",
                "impact": "Alto",
                "description": "Clássico: mudar ID na URL e acessar dados alheios"
            }
        ]
    },

    "web_server": {
        "Spoofing": [
            {
                "threat": "Certificado SSL vencido ou auto-assinado",
                "impact": "Alto",
                "description": "Man-in-the-middle fica fácil, sempre renovar certificado"
            }
        ],
        "Tampering": [
            {
                "threat": "XSS e CSRF não tratados",
                "impact": "Alto",
                "description": "Já vi aplicação inteira comprometida por XSS stored"
            }
        ],
        "Repudiation": [
            {
                "threat": "Access logs desabilitados ou não rotacionados",
                "impact": "Médio",
                "description": "Disco enche ou não tem log quando precisa investigar"
            }
        ],
        "Information Disclosure": [
            {
                "threat": "Headers que expõem tecnologia e versão",
                "impact": "Médio",
                "description": "Server: nginx/1.18.0 facilita exploit conhecido"
            }
        ],
        "Denial of Service": [
            {
                "threat": "Sem proteção contra DDoS",
                "impact": "Alto",
                "description": "Sem CloudFlare ou WAF, qualquer script kiddie derruba"
            }
        ],
        "Elevation of Privilege": [
            {
                "threat": "Nginx/Apache com CVE conhecido",
                "impact": "Alto",
                "description": "Sempre atualizar, CVEs críticos saem direto"
            }
        ]
    },

    "api_gateway": {
        "Spoofing": [
            {
                "threat": "API Key simples sem rotação",
                "impact": "Alto",
                "description": "API key vaza no github e fica lá pra sempre"
            }
        ],
        "Tampering": [
            {
                "threat": "Payload sem validação de schema",
                "impact": "Alto",
                "description": "Aceitar qualquer JSON sem validar é pedir pra dar ruim"
            }
        ],
        "Repudiation": [
            {
                "threat": "Logs de API sem correlation ID",
                "impact": "Médio",
                "description": "Impossível rastrear uma request end-to-end"
            }
        ],
        "Information Disclosure": [
            {
                "threat": "Erro 500 retornando stack trace completo",
                "impact": "Médio",
                "description": "Vazamento de paths internos e tecnologias usadas"
            },
            {
                "threat": "GraphQL introspection em produção",
                "impact": "Alto",
                "description": "Expõe todo schema da API, desabilitar em prod"
            }
        ],
        "Denial of Service": [
            {
                "threat": "Sem rate limiting por cliente",
                "impact": "Alto",
                "description": "Um cliente mal comportado derruba pra todo mundo"
            }
        ],
        "Elevation of Privilege": [
            {
                "threat": "Bypass de auth mudando header ou método HTTP",
                "impact": "Alto",
                "description": "Já vi GET público e POST protegido no mesmo endpoint"
            }
        ]
    },

    "app_server": {
        "Spoofing": [
            {
                "threat": "Service-to-service sem mTLS",
                "impact": "Alto",
                "description": "Qualquer container na rede pode chamar seu serviço"
            }
        ],
        "Tampering": [
            {
                "threat": "Injeção SQL por concatenação de string",
                "impact": "Crítico",
                "description": "NUNCA concatenar, sempre usar prepared statement"
            },
            {
                "threat": "Command injection via system() ou exec()",
                "impact": "Crítico",
                "description": "Executar comando do sistema com input do user = game over"
            }
        ],
        "Repudiation": [
            {
                "threat": "Log só no stdout sem shipping pra centralizado",
                "impact": "Médio",
                "description": "Container morre, log vai junto. Sempre usar ELK/Datadog"
            }
        ],
        "Information Disclosure": [
            {
                "threat": "Secrets hardcoded no código fonte",
                "impact": "Crítico",
                "description": "Já achei AWS key hardcoded em .py commitado no git"
            },
            {
                "threat": "Ambiente de dev com dados de produção",
                "impact": "Crítico",
                "description": "LGPD/GDPR = multa pesada se vazar"
            }
        ],
        "Denial of Service": [
            {
                "threat": "Regex mal escrito causando ReDoS",
                "impact": "Alto",
                "description": "Input específico trava CPU 100%, cuidado com regex complexo"
            },
            {
                "threat": "Memory leak em loop ou cache sem limite",
                "impact": "Alto",
                "description": "Aplicação vai comendo RAM até OOM Killer matar"
            }
        ],
        "Elevation of Privilege": [
            {
                "threat": "Desserialização de pickle/yaml sem sanitizar",
                "impact": "Crítico",
                "description": "RCE trivial, nunca desserializar input não confiável"
            },
            {
                "threat": "Container rodando como root",
                "impact": "Alto",
                "description": "Se escapar do container, vira root no host"
            }
        ]
    },

    # Database é onde mais vi problema em prod
    "database": {
        "Spoofing": [
            {
                "threat": "Senha de DB em .env commitado no git",
                "impact": "Crítico",
                "description": "Clássico, use secret manager (AWS Secrets/Vault)"
            },
            {
                "threat": "Conexão sem SSL/TLS",
                "impact": "Alto",
                "description": "Credenciais trafegam em plaintext na rede"
            }
        ],
        "Tampering": [
            {
                "threat": "SQL Injection via concatenação",
                "impact": "Crítico",
                "description": "Já vi DELETE * FROM users por SQLi, sempre prepared statement"
            },
            {
                "threat": "Sem foreign keys e constraints",
                "impact": "Médio",
                "description": "Dados órfãos e inconsistentes quebram a app depois"
            }
        ],
        "Repudiation": [
            {
                "threat": "Sem trigger de audit em tabelas sensíveis",
                "impact": "Médio",
                "description": "UPDATE/DELETE sem saber quem fez e quando"
            }
        ],
        "Information Disclosure": [
            {
                "threat": "Dump de produção usado em dev/staging",
                "impact": "Crítico",
                "description": "Dev tem CPF, cartão de crédito real = vazamento certo"
            },
            {
                "threat": "Backup em S3 bucket público",
                "impact": "Crítico",
                "description": "Já vi empresa vazar 10M de registros assim"
            },
            {
                "threat": "Coluna de senha sem hash ou com MD5",
                "impact": "Crítico",
                "description": "Sempre bcrypt/argon2, MD5 é quebrado em segundos"
            }
        ],
        "Denial of Service": [
            {
                "threat": "Connection leak - app não fecha conexão",
                "impact": "Alto",
                "description": "Max connections atingido = timeout pra todo mundo"
            },
            {
                "threat": "Query N+1 ou SELECT * sem WHERE/LIMIT",
                "impact": "Alto",
                "description": "Performa OK com 100 linhas, trava com 10M"
            },
            {
                "threat": "Sem índice em colunas de busca",
                "impact": "Médio",
                "description": "Full table scan mata o DB quando escala"
            }
        ],
        "Elevation of Privilege": [
            {
                "threat": "User da aplicação com DROP/ALTER/GRANT",
                "impact": "Crítico",
                "description": "App só precisa de SELECT/INSERT/UPDATE, resto é risco"
            },
            {
                "threat": "PostgreSQL com trust no pg_hba.conf",
                "impact": "Crítico",
                "description": "Qualquer um na rede entra sem senha"
            }
        ]
    },

    "cache": {
        "Spoofing": [
            {
                "threat": "Redis sem senha (requirepass)",
                "impact": "Alto",
                "description": "Redis padrão = sem auth, sempre setar senha"
            }
        ],
        "Tampering": [
            {
                "threat": "Cache poisoning via header injection",
                "impact": "Alto",
                "description": "Atacante injeta resposta maliciosa no cache"
            }
        ],
        "Repudiation": [
            {
                "threat": "Sem log de operações no cache",
                "impact": "Baixo",
                "description": "Dificulta troubleshooting mas não é crítico"
            }
        ],
        "Information Disclosure": [
            {
                "threat": "Dados sensíveis em cache sem TTL",
                "impact": "Alto",
                "description": "Token expirado fica no cache pra sempre"
            }
        ],
        "Denial of Service": [
            {
                "threat": "Thundering herd quando cache expira",
                "impact": "Alto",
                "description": "1000 requests batem no DB ao mesmo tempo"
            }
        ],
        "Elevation of Privilege": [
            {
                "threat": "Redis com comando CONFIG habilitado",
                "impact": "Alto",
                "description": "Atacante pode mudar configuração do Redis"
            }
        ]
    },

    "storage": {
        "Spoofing": [
            {
                "threat": "S3 bucket sem verificação de origem",
                "impact": "Médio",
                "description": "Qualquer um pode fazer PUT se tiver a URL"
            }
        ],
        "Tampering": [
            {
                "threat": "Objeto pode ser sobrescrito sem controle",
                "impact": "Médio",
                "description": "Sem versionamento, arquivo é perdido"
            }
        ],
        "Repudiation": [
            {
                "threat": "S3 access log desabilitado",
                "impact": "Baixo",
                "description": "Não sabe quem acessou/deletou o quê"
            }
        ],
        "Information Disclosure": [
            {
                "threat": "Bucket S3 público por erro de configuração",
                "impact": "Crítico",
                "description": "Clássico, S3 por padrão é privado mas um comando errado = exposto"
            },
            {
                "threat": "Upload de arquivo sem validação de tipo",
                "impact": "Alto",
                "description": "User faz upload de .php e executa código"
            }
        ],
        "Denial of Service": [
            {
                "threat": "Upload sem limite de tamanho",
                "impact": "Médio",
                "description": "Atacante sobe arquivo de 50GB e enche o bucket"
            }
        ],
        "Elevation of Privilege": [
            {
                "threat": "IAM role com s3:* no bucket",
                "impact": "Alto",
                "description": "Princípio do menor privilégio, só dar PutObject/GetObject"
            }
        ]
    },

    "load_balancer": {
        "Spoofing": [
            {
                "threat": "Health check exposto publicamente",
                "impact": "Baixo",
                "description": "Revela IPs internos e status dos backends"
            }
        ],
        "Tampering": [
            {
                "threat": "Header X-Forwarded-For não validado",
                "impact": "Médio",
                "description": "Cliente pode spoofar IP de origem"
            }
        ],
        "Repudiation": [
            {
                "threat": "Access logs do LB não habilitados",
                "impact": "Médio",
                "description": "Perde visibilidade de quem acessou o que"
            }
        ],
        "Information Disclosure": [
            {
                "threat": "Header Server expõe versão do LB",
                "impact": "Baixo",
                "description": "Facilita busca de CVEs conhecidos"
            }
        ],
        "Denial of Service": [
            {
                "threat": "Sem proteção contra Slowloris",
                "impact": "Alto",
                "description": "Ataque de conexão lenta esgota workers"
            }
        ],
        "Elevation of Privilege": [
            {
                "threat": "LB com CVE de path traversal",
                "impact": "Alto",
                "description": "Sempre atualizar HAProxy/Nginx/ALB"
            }
        ]
    },

    "firewall": {
        "Spoofing": [
            {
                "threat": "Regras permitem IP spoofing",
                "impact": "Médio",
                "description": "Validar source IP na borda"
            }
        ],
        "Tampering": [
            {
                "threat": "Regras muito permissivas (0.0.0.0/0)",
                "impact": "Alto",
                "description": "Princípio do menor privilégio, whitelist específico"
            }
        ],
        "Repudiation": [
            {
                "threat": "Logs de firewall não coletados",
                "impact": "Médio",
                "description": "Não detecta tentativas de ataque"
            }
        ],
        "Information Disclosure": [
            {
                "threat": "Port scan revela serviços internos",
                "impact": "Médio",
                "description": "Fechar portas não usadas, só expor necessário"
            }
        ],
        "Denial of Service": [
            {
                "threat": "SYN flood sem proteção",
                "impact": "Alto",
                "description": "Firewall precisa ter SYN cookies habilitado"
            }
        ],
        "Elevation of Privilege": [
            {
                "threat": "Firewall desatualizado com bypass conhecido",
                "impact": "Crítico",
                "description": "CVE de bypass em firewall = game over"
            }
        ]
    },

    "auth_service": {
        "Spoofing": [
            {
                "threat": "JWT sem verificação de assinatura",
                "impact": "Crítico",
                "description": "Cliente forja token válido, sempre validar signature"
            },
            {
                "threat": "OAuth redirect_uri não validado",
                "impact": "Alto",
                "description": "Atacante redireciona código de auth pra ele"
            }
        ],
        "Tampering": [
            {
                "threat": "Token sem claim de exp (expiration)",
                "impact": "Alto",
                "description": "Token vive pra sempre se não tiver expiração"
            }
        ],
        "Repudiation": [
            {
                "threat": "Login/logout sem audit log",
                "impact": "Médio",
                "description": "Não detecta tentativa de brute force"
            }
        ],
        "Information Disclosure": [
            {
                "threat": "Token com dados sensíveis no payload",
                "impact": "Alto",
                "description": "JWT é Base64, não é criptografia, qualquer um decodifica"
            }
        ],
        "Denial of Service": [
            {
                "threat": "Sem rate limit em /login",
                "impact": "Alto",
                "description": "Brute force de senha sem throttling"
            }
        ],
        "Elevation of Privilege": [
            {
                "threat": "Role/scope manipulation no token",
                "impact": "Crítico",
                "description": "User vira admin mudando claim no JWT"
            }
        ]
    }
}

# Contramedidas - respostas que eu daria em code review
COUNTERMEASURES = {
    "SQL Injection": [
        "Usar prepared statements/parameterized queries SEMPRE",
        "ORM ajuda mas não resolve tudo, raw queries precisam de parameterização",
        "Input validation é defesa em profundidade, mas não substitui prepared statement"
    ],

    "XSS e CSRF não tratados": [
        "CSP header configurado (Content-Security-Policy)",
        "Escape de HTML na renderização (usar framework que já faz isso)",
        "CSRF token em todos os forms"
    ],

    "Senha de DB em .env commitado no git": [
        "AWS Secrets Manager ou HashiCorp Vault",
        "Nunca commitar .env, adicionar no .gitignore",
        "Se já commitou, rotacionar senha imediatamente e reescrever histórico do git"
    ],

    "Dados de produção usado em dev/staging": [
        "Criar script de anonimização de dados",
        "Gerador de dados fake (Faker, Mimesis)",
        "Se precisar testar bug, dump parcial com dados específicos anonimizados"
    ],

    "API Key simples sem rotação": [
        "OAuth 2.0 ou mTLS para service-to-service",
        "Rate limiting por client_id",
        "Política de rotação automática a cada X meses"
    ],

    "Connection leak - app não fecha conexão": [
        "Usar connection pool (HikariCP, pg-pool)",
        "Context manager em Python (with statement)",
        "Monitorar métrica de conexões ativas no DB"
    ],

    "Sem rate limiting por cliente": [
        "Redis com sliding window ou token bucket",
        "API Gateway já tem rate limit built-in (AWS API Gateway, Kong)",
        "Fail2ban para bloquear IPs abusivos"
    ],

    "Container rodando como root": [
        "USER directive no Dockerfile",
        "runAsNonRoot no Kubernetes securityContext",
        "Usar imagem distroless quando possível"
    ],

    "Bucket S3 público por erro de configuração": [
        "Block Public Access habilitado na conta AWS",
        "Bucket policy review periódico",
        "AWS Config rule alertando sobre bucket público"
    ],

    "JWT sem verificação de assinatura": [
        "Sempre validar signature com a chave pública",
        "Usar biblioteca confiável (PyJWT, jsonwebtoken), não implementar do zero",
        "Verificar claims: exp, iss, aud"
    ]
}

def get_threats_for_component(component_type):
    """
    Retorna ameaças STRIDE para um tipo de componente
    Nota: Nem todos componentes tem todas categorias mapeadas ainda
    """
    return STRIDE_THREATS.get(component_type, {})

def get_countermeasures(threat_name):
    """
    Busca contramedidas para uma ameaça específica
    TODO: expandir essa base quando tiver tempo
    """
    # Busca exata primeiro
    if threat_name in COUNTERMEASURES:
        return COUNTERMEASURES[threat_name]

    # Busca parcial por substring
    for key in COUNTERMEASURES:
        if key.lower() in threat_name.lower() or threat_name.lower() in key.lower():
            return COUNTERMEASURES[key]

    # Fallback genérico se não achar nada específico
    return [
        "Revisar documentação OWASP sobre essa ameaça",
        "Fazer threat modeling específico para o contexto",
        "Consultar time de segurança"
    ]

def get_all_components():
    """Lista todos os componentes mapeados"""
    return list(STRIDE_THREATS.keys())

def get_impact_priority(impact):
    """
    Converte impacto pra número pra ordenação
    Crítico > Alto > Médio > Baixo
    """
    priorities = {
        "Crítico": 4,
        "Alto": 3,
        "Médio": 2,
        "Baixo": 1
    }
    return priorities.get(impact, 0)
