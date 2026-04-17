# Dubai Pro Pinturas — SEO Pipeline

Repositório principal do site e pipeline de automação SEO.

## Como funciona

O GitHub Actions executa automaticamente **toda segunda e quinta-feira às 08h (Dubai time)**:

1. Analisa nosso site vs concorrentes (meta tags, headings, word count, keywords)
2. Identifica gaps e oportunidades de melhoria
3. Gera sugestões de conteúdo otimizado com IA (Claude)
4. Abre um **Pull Request** com as mudanças propostas para revisão

## Revisão dos PRs

- Acesse a aba **Pull Requests** no GitHub
- Leia o relatório e o diff das mudanças
- Ajuste o que quiser diretamente no PR
- Clique em **Merge** para publicar no site automaticamente

## Estrutura

```
├── .github/workflows/
│   ├── seo-analysis.yml   ← Análise 2x/semana
│   └── deploy.yml         ← Deploy automático ao mergear
├── site/                  ← Arquivos PHP/HTML do site
├── content/               ← Textos em JSON (editados pelo pipeline)
│   └── home.json
└── seo/
    ├── scripts/           ← Scripts Python do pipeline
    │   ├── analyze.py
    │   ├── competitors.py
    │   ├── content_optimizer.py
    │   └── pr_creator.py
    ├── config/            ← Configurações (edite aqui)
    │   ├── competitors.json   ← URLs dos concorrentes
    │   └── keywords.json      ← Keywords-alvo por página
    └── reports/           ← Histórico de relatórios gerados
```

## Configuração Inicial (Secrets do GitHub)

Em `Settings → Secrets and variables → Actions`, adicione:

| Secret | Descrição |
|--------|-----------|
| `ANTHROPIC_API_KEY` | Chave da API Claude (anthropic.com) |
| `SERP_API_KEY` | Chave SerpAPI (opcional, para rankings) |
| `FTP_SERVER` | Endereço do servidor FTP |
| `FTP_USERNAME` | Usuário FTP |
| `FTP_PASSWORD` | Senha FTP |

## Editando Concorrentes e Keywords

Edite diretamente os arquivos em `seo/config/` e faça commit no `main`.
O pipeline usa esses arquivos na próxima rodada automática.
