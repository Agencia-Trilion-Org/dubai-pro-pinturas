"""
SEO Analysis Script — Dubai Pro Pinturas
Orquestra toda a análise e cria o Pull Request
Roda 2x/semana via GitHub Actions (segunda e quinta, 08h Dubai)
"""

import json
import os
import datetime
from pathlib import Path

from competitors import CompetitorAnalyzer
from content_optimizer import ContentOptimizer
from pr_creator import PRCreator


def main():
    today = datetime.date.today()
    print(f"\n{'='*60}")
    print(f"  SEO Pipeline — Dubai Pro Pinturas")
    print(f"  Rodada: {today.strftime('%d/%m/%Y')} ({today.strftime('%A')})")
    print(f"{'='*60}\n")

    # ── Carregar configurações ─────────────────────────────────────
    config_dir = Path("seo/config")
    with open(config_dir / "competitors.json", encoding="utf-8") as f:
        comp_config = json.load(f)
    with open(config_dir / "keywords.json", encoding="utf-8") as f:
        kw_config = json.load(f)

    # ── 1. Analisar nosso site + concorrentes ──────────────────────
    print("📡 Coletando dados dos concorrentes...")
    analyzer = CompetitorAnalyzer(comp_config)
    report = analyzer.run_full_analysis()
    print(f"   ✔ {len(report['competitors'])} concorrentes analisados")
    print(f"   ✔ {len(report['gaps'])} gaps identificados\n")

    # ── 2. Gerar sugestões de conteúdo com IA ─────────────────────
    print("🤖 Gerando sugestões com Claude AI...")
    optimizer = ContentOptimizer(kw_config)
    suggestions = optimizer.generate_suggestions(report)
    n_changes = len(suggestions.get("content_changes", []))
    print(f"   ✔ {n_changes} mudanças de conteúdo sugeridas\n")

    # ── 3. Salvar relatório ───────────────────────────────────────
    report_dir = Path(f"seo/reports/{today}")
    report_dir.mkdir(parents=True, exist_ok=True)

    with open(report_dir / "analysis.md", "w", encoding="utf-8") as f:
        f.write(report["markdown"])

    with open(report_dir / "opportunities.json", "w", encoding="utf-8") as f:
        json.dump(suggestions, f, indent=2, ensure_ascii=False)

    # Atualizar symlink "latest"
    latest = Path("seo/reports/latest")
    if latest.is_symlink():
        latest.unlink()
    latest.symlink_to(str(today))
    print(f"📁 Relatório salvo em: seo/reports/{today}/\n")

    # ── 4. Criar Pull Request ─────────────────────────────────────
    if n_changes > 0:
        print("🔀 Criando Pull Request...")
        creator = PRCreator()
        pr_url = creator.create_pr(suggestions, report)
        print(f"   ✅ Pull Request criado com sucesso!")
        print(f"   🔗 {pr_url}\n")
    else:
        print("ℹ️  Nenhuma mudança crítica nesta rodada. PR não criado.\n")

    print("✨ Análise concluída!\n")


if __name__ == "__main__":
    main()
