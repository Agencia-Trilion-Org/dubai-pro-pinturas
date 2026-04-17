"""
Módulo de geração de conteúdo otimizado — Dubai Pro Pinturas
Usa Claude API para sugerir melhorias baseadas nos gaps identificados
Tom: luxo, profissionalismo, mercado premium de Dubai
"""

import anthropic
import json
import os


class ContentOptimizer:
    SYSTEM_PROMPT = """Você é um especialista em SEO e copywriting para o mercado de luxo em Dubai.

Sua especialidade é criar conteúdo premium em inglês para empresas de pintura e acabamento de alto padrão
que atendem expatriados e moradores de alto poder aquisitivo nos Emirados Árabes Unidos.

Diretrizes de tom e voz:
- Sofisticado, confiante e profissional — nunca genérico
- Foco em qualidade, precisão e exclusividade
- Linguagem que ressoa com o público premium de Dubai (expatriados, proprietários de villas, empresários)
- Evitar clichês como "best", "top-quality" sem evidências
- Preferir diferenciais concretos: experiência, materiais, garantias, pontualidade"""

    def __init__(self, kw_config: dict):
        self.kw_config = kw_config
        self.client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    def generate_suggestions(self, analysis: dict) -> dict:
        gaps_text = json.dumps(analysis.get("gaps", []), ensure_ascii=False, indent=2)
        our_site = json.dumps(analysis.get("our_site", {}), ensure_ascii=False, indent=2)
        kw_text = json.dumps(self.kw_config, ensure_ascii=False, indent=2)

        user_prompt = f"""Analise os dados SEO abaixo e gere sugestões de otimização para o site Dubai Pro Pinturas.

## Dados do nosso site (atual):
```json
{our_site}
```

## Gaps identificados vs concorrentes:
```json
{gaps_text}
```

## Keywords-alvo por página:
```json
{kw_text}
```

## Sua tarefa:
Gere sugestões de otimização focadas em conversão e ranking. Responda APENAS com JSON válido, sem markdown ao redor:

{{
  "summary": "Resumo executivo em 2-3 frases com os pontos mais críticos",
  "priority_actions": [
    "Ação 1 específica e acionável",
    "Ação 2 específica e acionável",
    "Ação 3 específica e acionável"
  ],
  "content_changes": [
    {{
      "file": "content/home.json",
      "field": "meta_title",
      "current": "texto atual (copie do nosso site data)",
      "suggested": "novo texto otimizado com keyword primária",
      "reason": "motivo técnico da mudança"
    }}
  ],
  "new_content_blocks": [
    {{
      "page": "/",
      "type": "FAQ",
      "title": "título do bloco",
      "content": "conteúdo completo para adicionar na página"
    }}
  ],
  "technical_fixes": [
    "Fix técnico 1",
    "Fix técnico 2"
  ]
}}"""

        response = self.client.messages.create(
            model="claude-opus-4-6",
            max_tokens=3000,
            system=self.SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_prompt}]
        )

        raw = response.content[0].text.strip()

        # Limpar markdown code block se vier junto
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        if raw.endswith("```"):
            raw = raw[:-3]

        try:
            return json.loads(raw.strip())
        except json.JSONDecodeError as e:
            print(f"⚠️ JSON inválido do Claude: {e}")
            return {
                "summary": raw[:500],
                "priority_actions": [],
                "content_changes": [],
                "new_content_blocks": [],
                "technical_fixes": []
            }
