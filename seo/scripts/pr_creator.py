"""
Módulo de criação de Pull Request — Dubai Pro Pinturas
Cria branch, aplica mudanças de conteúdo e abre PR para revisão do Marcos
"""

import os
import json
import datetime
from github import Github, GithubException


class PRCreator:
    def __init__(self):
        token = os.getenv("GITHUB_TOKEN")
        repo_name = os.getenv("GITHUB_REPOSITORY")

        if not token or not repo_name:
            raise EnvironmentError(
                "GITHUB_TOKEN e GITHUB_REPOSITORY são obrigatórios."
            )

        self.github = Github(token)
        self.repo = self.github.get_repo(repo_name)

    def create_pr(self, suggestions: dict, analysis: dict) -> str:
        today = datetime.date.today()
        branch_name = f"seo/auto-{today}"

        # ── Criar branch a partir do main ─────────────────────────
        main_ref = self.repo.get_git_ref("heads/main")
        try:
            self.repo.create_git_ref(
                ref=f"refs/heads/{branch_name}",
                sha=main_ref.object.sha
            )
            print(f"   Branch criado: {branch_name}")
        except GithubException as e:
            if "already exists" in str(e):
                print(f"   Branch já existe: {branch_name}")
            else:
                raise

        # ── Aplicar mudanças de conteúdo sugeridas ────────────────
        applied = 0
        for change in suggestions.get("content_changes", []):
            success = self._apply_change(branch_name, change)
            if success:
                applied += 1

        # ── Salvar relatório no branch ────────────────────────────
        report_md = analysis.get("markdown", f"# Relatório SEO — {today}\n\nSem dados.")
        opp_json = json.dumps(suggestions, indent=2, ensure_ascii=False)

        self._upsert_file(
            branch=branch_name,
            path=f"seo/reports/{today}/analysis.md",
            content=report_md,
            message=f"docs(seo): análise de concorrência {today}",
        )
        self._upsert_file(
            branch=branch_name,
            path=f"seo/reports/{today}/opportunities.json",
            content=opp_json,
            message=f"docs(seo): oportunidades detectadas {today}",
        )

        # ── Criar Pull Request ────────────────────────────────────
        pr_body = self._build_pr_body(suggestions, analysis, today, applied)
        pr = self.repo.create_pull(
            title=f"🔍 Otimização SEO — {today}",
            body=pr_body,
            head=branch_name,
            base="main",
        )

        # Labels (cria se não existirem)
        for label_name, color in [("seo", "0075ca"), ("auto-generated", "e4e669")]:
            try:
                pr.add_to_labels(label_name)
            except GithubException:
                try:
                    self.repo.create_label(label_name, color)
                    pr.add_to_labels(label_name)
                except Exception:
                    pass  # Labels são opcionais

        return pr.html_url

    # ── Aplicar mudança em arquivo JSON de conteúdo ───────────────
    def _apply_change(self, branch: str, change: dict) -> bool:
        file_path = change.get("file", "")
        field = change.get("field", "")
        suggested = change.get("suggested", "")

        if not all([file_path, field, suggested]):
            return False

        try:
            contents = self.repo.get_contents(file_path, ref=branch)
            current_data = json.loads(contents.decoded_content)
            current_data[field] = suggested
            self.repo.update_file(
                path=file_path,
                message=f"seo: otimiza '{field}' em {file_path}",
                content=json.dumps(current_data, indent=2, ensure_ascii=False) + "\n",
                sha=contents.sha,
                branch=branch,
            )
            print(f"   ✔ {file_path} → {field} atualizado")
            return True
        except Exception as e:
            print(f"   ⚠️ Não foi possível atualizar {file_path}/{field}: {e}")
            return False

    # ── Criar ou atualizar arquivo no branch ──────────────────────
    def _upsert_file(self, branch: str, path: str, content: str, message: str):
        try:
            existing = self.repo.get_contents(path, ref=branch)
            self.repo.update_file(
                path=path,
                message=message,
                content=content,
                sha=existing.sha,
                branch=branch,
            )
        except GithubException:
            self.repo.create_file(
                path=path,
                message=message,
                content=content,
                branch=branch,
            )

    # ── Corpo do Pull Request ─────────────────────────────────────
    def _build_pr_body(
        self, suggestions: dict, analysis: dict, today: datetime.date, applied: int
    ) -> str:
        actions = "\n".join(
            f"- [ ] {a}" for a in suggestions.get("priority_actions", [])
        )

        changes = suggestions.get("content_changes", [])
        if changes:
            table_rows = "\n".join(
                f"| `{c.get('file','')}` | `{c.get('field','')}` | {c.get('reason','')} |"
                for c in changes
            )
            changes_section = f"""### 📝 Mudanças de Conteúdo ({applied} aplicadas)
| Arquivo | Campo | Motivo |
|---------|-------|--------|
{table_rows}"""
        else:
            changes_section = "_Nenhuma mudança de conteúdo nesta rodada._"

        tech_fixes = suggestions.get("technical_fixes", [])
        tech_section = (
            "\n".join(f"- {f}" for f in tech_fixes)
            if tech_fixes
            else "_Nenhum fix técnico urgente._"
        )

        gaps = analysis.get("gaps", [])
        gaps_section = (
            "\n".join(
                f"- {'🔴' if g['priority'] == 'alta' else '🟡'} **[{g['priority'].upper()}]** {g['message']}"
                for g in gaps
            )
            if gaps
            else "_Nenhum gap crítico identificado._"
        )

        return f"""## 🔍 Relatório de Otimização SEO — {today}

> **Gerado automaticamente pelo SEO Pipeline.** Revise as mudanças, ajuste se necessário e clique em **Merge** para publicar.
> Para reprovar: feche este PR sem mergear.

---

### 📋 Resumo Executivo
{suggestions.get("summary", "N/A")}

---

### ✅ Ações Prioritárias
{actions}

---

{changes_section}

---

### 🔧 Fixes Técnicos Recomendados
{tech_section}

---

### ⚠️ Gaps vs Concorrentes
{gaps_section}

---

### 📎 Relatório Completo
→ `seo/reports/{today}/analysis.md`
→ `seo/reports/{today}/opportunities.json`

---
*🤖 Dubai Pro Pinturas SEO Pipeline · {today} · Revisão necessária antes do merge*
"""
