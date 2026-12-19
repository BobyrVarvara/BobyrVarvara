import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
USER = "BobyrVarvara"

def fetch_raw(repo: str, path: str) -> str:
    url = f"https://githubusercontent.com{USER}/{repo}/main/{path}"
    with urllib.request.urlopen(url, timeout=15) as resp:
        return resp.read().decode("utf-8")

def fix_links_for_profile(text: str, repo: str) -> str:
    blob_base = f"https://github.com{USER}/{repo}/blob/main/"
    raw_base = f"https://githubusercontent.com{USER}/{repo}/main/"

    text = re.sub(
        r'src="\./([^"]+\.(?:png|jpg|jpeg|svg))"',
        rf'src="{raw_base}\1"',
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(
        r'!\[([^\]]*)\]\(\./([^)]+\.(?:png|jpg|jpeg|svg))\)',
        rf'![\1]({raw_base}\2)',
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(
        r'href="\./([^"]+)"',
        rf'href="{blob_base}\1"',
        text,
    )
    text = re.sub(
        r'\]\(\./([^)]+)\)',
        rf']({blob_base}\1)',
        text,
    )
    return text

def build_tripplan_block() -> str:
    raw = fetch_raw("TripPlan", "README.md")
    lines = raw.splitlines()
    body = "\n".join(lines[1:] if lines and lines[0].startswith("# ") else lines).strip()

    body = re.sub(
        r'<blockquote>\s*<details>\s*<summary>📦.*?</details>\s*</blockquote>',
        '',
        body,
        flags=re.DOTALL,
    )
    body = re.sub(
        r'<blockquote>\s*<details>\s*<summary>📖.*?</details>\s*</blockquote>',
        '',
        body,
        flags=re.DOTALL,
    )
    body = fix_links_for_profile(body, "TripPlan")

    return (
        "<details>\n"
        "<summary><h3>📱 1. TripPlan — система планирования путешествий (Дипломный проект)</h3></summary>\n\n"
        f"{body}\n\n"
        f"🚀 [Открыть репозиторий TripPlan целиком](https://github.com{USER}/TripPlan)\n"
        "</details>"
    )

def build_sandbox_block(sandbox_raw: str) -> str:
    sections_match = re.search(
        r"<!-- START_SANDBOX_SECTIONS -->(.*?)<!-- END_SANDBOX_SECTIONS -->",
        sandbox_raw,
        flags=re.DOTALL,
    )
    sections_text = sections_match.group(1).strip() if sections_match else ""

    summary_cards = []
    for block in re.finditer(r"<details>\s*<summary><h3>(.*?)</h3></summary>(.*?)</details>", sections_text, flags=re.DOTALL):
        sec_title = block.group(1).strip()
        sec_inner = block.group(2).strip()
        intro_lines = []
        sub_items = []
        for line in sec_inner.splitlines():
            if line.startswith("<summary><b>"):
                item_title = re.sub(r"</?[^>]+>", "", line).strip()
                sub_items.append(f"  * {item_title}")
            elif not line.startswith("<") and not line.startswith("📄") and not line.startswith("📁") and not line.startswith("---") and not line.startswith("###"):
                if not sub_items and line.strip():
                    intro_lines.append(line.strip())

        card = f"* **{sec_title}**"
        if intro_lines:
            card += f" — {' '.join(intro_lines)}"
        if sub_items:
            card += "\n" + "\n".join(sub_items)
        summary_cards.append(card)

    overview = "\n\n".join(summary_cards)
    return (
        "<details>\n"
        "<summary><h3>🛠️ 2. SA Engineering Sandbox — база инженерных артефактов</h3></summary>\n\n"
        "Систематизированная база практических кейсов, архитектурных схем, API-спецификаций, SQL/Python-скриптов и шаблонов. "
        "Внутри репозитория каждый документ разворачивается прямо на странице:\n\n"
        f"{overview}\n\n"
        f"🚀 [Открыть репозиторий SA-Engineering-Sandbox и развернуть артефакты](https://github.com{USER}/SA-Engineering-Sandbox)\n"
        "</details>"
    )

def replace_block(text: str, marker: str, replacement: str) -> str:
    pattern = re.compile(
        rf"(<!-- START_{marker} -->).*?(<!-- END_{marker} -->)",
        flags=re.DOTALL,
    )
    return pattern.sub(lambda m: f"{m.group(1)}\n{replacement}\n{m.group(2)}", text)

def main() -> None:
    sandbox_raw = fetch_raw("SA-Engineering-Sandbox", "README.md")
    stats_match = re.search(
        r"<!-- START_STATS_TABLE -->(.*?)<!-- END_STATS_TABLE -->",
        sandbox_raw,
        flags=re.DOTALL,
    )
    stats_table = stats_match.group(1).strip() if stats_match else ""

    projects_md = f"{build_tripplan_block()}\n\n{build_sandbox_block(sandbox_raw)}"

    readme_path = ROOT / "README.md"
    content = readme_path.read_text(encoding="utf-8")
    content = replace_block(content, "SANDBOX_STATS", stats_table)
    content = replace_block(content, "PORTFOLIO_PROJECTS", projects_md)
    readme_path.write_text(content, encoding="utf-8")

if __name__ == "__main__":
    main()
