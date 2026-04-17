"""
Módulo de análise de concorrentes — Dubai Pro Pinturas
Coleta: title, meta description, headings, word count, canonical
Compara com nosso site e identifica gaps prioritários
"""

import requests
from bs4 import BeautifulSoup
import datetime
import json


class CompetitorAnalyzer:
    HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }

    def __init__(self, config: dict):
        self.config = config
        self.our_url = config["our_site"]
        self.competitors = config["competitors"]

    # ── Ponto de entrada ──────────────────────────────────────────
    def run_full_analysis(self) -> dict:
        results = {
            "date": str(datetime.date.today()),
            "our_site": self._analyze_page(self.our_url),
            "competitors": [],
            "gaps": [],
            "markdown": "",
        }

        for comp in self.competitors:
            comp_data = {"name": comp["name"], "url": comp["url"], "pages": []}
            for path in comp.get("pages_to_monitor", ["/"]):
                full_url = comp["url"].rstrip("/") + path
                comp_data["pages"].append(self._analyze_page(full_url))
            results["competitors"].append(comp_data)

        results["gaps"] = self._find_gaps(results)
        results["markdown"] = self._build_markdown(results)
        return results

    # ── Coleta de página ──────────────────────────────────────────
    def _analyze_page(self, url: str) -> dict:
        try:
            resp = requests.get(url, headers=self.HEADERS, timeout=12)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "lxml")

            text_body = soup.get_text(separator=" ", strip=True)
            word_count = len(text_body.split())

            return {
                "url": url,
                "status_code": resp.status_code,
                "title": soup.title.string.strip() if soup.title else "",
                "meta_description": self._get_meta(soup, "description"),
                "meta_keywords": self._get_meta(soup, "keywords"),
                "canonical": self._get_canonical(soup),
                "h1": [h.get_text(strip=True) for h in soup.find_all("h1")],
                "h2": [h.get_text(strip=True) for h in soup.find_all("h2")][:8],
                "word_count": word_count,
                "images_without_alt": len([
                    img for img in soup.find_all("img")
                    if not img.get("alt")
                ]),
                "internal_links": len([
                    a for a in soup.find_all("a", href=True)
                    if not a["href"].startswith("http")
                ]),
            }
        except Exception as e:
            return {"url": url, "error": str(e)}

    # ── Utilitários ───────────────────────────────────────────────
    def _get_meta(self, soup, name: str) -> str:
        tag = soup.find("meta", attrs={"name": name})
        if tag and tag.get("content"):
            return tag["content"]
        # Open Graph fallback
        og = soup.find("meta", attrs={"property": f"og:{name}"})
        return og["content"] if og and og.get("content") else ""

    def _get_canonical(self, soup) -> str:
        tag = soup.find("link", attrs={"rel": "canonical"})
        return tag["href"] if tag and tag.get("href") else ""

    # ── Identificação de gaps ─────────────────────────────────────
    def _find_gaps(self, data: dict) -> list:
        gaps = []
        our = data["our_site"]
        our_wc = our.get("word_count", 0)
        our_title_len = len(our.get("title", ""))
        our_desc_len = len(our.get("meta_description", ""))

        for comp in data["competitors"]:
            for page in comp["pages"]:
                if page.get("error"):
                    continue

                # Gap: word count
                comp_wc = page.get("word_count", 0)
                if comp_wc > our_wc * 1.25:
                    ratio = round(comp_wc / max(our_wc, 1), 1)
                    gaps.append({
                        "type": "word_count",
                        "competitor": comp["name"],
                        "message": (
                            f"{comp['name']} tem {comp_wc} palavras vs nossas {our_wc} "
                            f"({ratio}× mais conteúdo)"
                        ),
                        "priority": "alta" if ratio >= 2 else "média",
                    })

                # Gap: title muito curto no nosso site
                if our_title_len < 40:
                    gaps.append({
                        "type": "title_length",
                        "competitor": None,
                        "message": f"Nosso title tem {our_title_len} chars (ideal: 50-60)",
                        "priority": "alta",
                    })

                # Gap: meta description ausente ou muito curta
                if our_desc_len < 80:
                    gaps.append({
                        "type": "meta_description",
                        "competitor": None,
                        "message": f"Meta description tem {our_desc_len} chars (ideal: 140-160)",
                        "priority": "alta",
                    })

                # Gap: imagens sem alt
                if page.get("images_without_alt", 0) > 3:
                    gaps.append({
                        "type": "images_alt",
                        "competitor": comp["name"],
                        "message": f"Nosso site pode ter imagens sem atributo alt (verificar)",
                        "priority": "média",
                    })

        # Remover duplicatas por type
        seen = set()
        unique_gaps = []
        for g in gaps:
            key = g["type"]
            if key not in seen:
                seen.add(key)
                unique_gaps.append(g)

        return unique_gaps

    # ── Relatório Markdown ────────────────────────────────────────
    def _build_markdown(self, data: dict) -> str:
        our = data["our_site"]
        lines = [
            f"# 📊 Relatório SEO — {data['date']}",
            "",
            "## Nosso Site",
            f"- **URL:** {our.get('url', 'N/A')}",
            f"- **Title:** {our.get('title', 'N/A')}",
            f"- **Meta Description:** {our.get('meta_description', 'N/A')}",
            f"- **H1:** {', '.join(our.get('h1', [])) or 'Nenhum'}",
            f"- **Word Count:** {our.get('word_count', 0)} palavras",
            f"- **Canonical:** {our.get('canonical', 'Não definido')}",
            "",
            "## 🔍 Concorrentes",
        ]

        for comp in data["competitors"]:
            lines.append(f"\n### {comp['name']}")
            for page in comp["pages"]:
                if page.get("error"):
                    lines.append(f"- ❌ `{page['url']}` — {page['error']}")
                    continue
                lines += [
                    f"- **{page['url']}**",
                    f"  - Title: _{page.get('title', 'N/A')}_",
                    f"  - Word Count: **{page.get('word_count', 0)}** palavras",
                    f"  - H1: {', '.join(page.get('h1', [])) or 'Nenhum'}",
                    f"  - H2s: {', '.join(page.get('h2', [])[:3]) or 'Nenhum'}",
                ]

        if data["gaps"]:
            lines += ["", "## ⚠️ Gaps Identificados"]
            for g in data["gaps"]:
                emoji = "🔴" if g["priority"] == "alta" else "🟡"
                lines.append(f"- {emoji} **[{g['priority'].upper()}]** {g['message']}")
        else:
            lines += ["", "## ✅ Nenhum gap crítico identificado nesta rodada."]

        return "\n".join(lines)
