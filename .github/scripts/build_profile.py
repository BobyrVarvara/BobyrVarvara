import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[3]
PROFILE_DIR = BASE_DIR / "profile"
TRIPPLAN_DIR = BASE_DIR / "tripplan"
SANDBOX_DIR = BASE_DIR / "sandbox"
USER = "BobyrVarvara"

def fix_links_for_profile(text: str, repo: str) -> str:
    blob_base = "/".join(["https://github.com", USER, repo, "blob", "main"]) + "/"
    raw_base = "/".join(["https://" + "raw." + "githubusercontent.com", USER, repo, "main"]) + "/"

    text = re.sub(
        r'src="(?:\./)?((?:diagrams|requirements|api|img)/[^"]+\.(?:png|jpg|jpeg|svg))"',
        rf'src="{raw_base}\1"',
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(
        r'!\[([^\]]*)\]\((?:\./)?((?:diagrams|requirements|api|img)/[^)]+\.(?:png|jpg|jpeg|svg))\)',
        rf'![\1]({raw_base}\2)',
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(
        r'href="(?:\./)?((?:diagrams|requirements|api|img)/[^"]+)"',
        rf'href="{blob_base}\1"',
        text,
    )
    text = re.sub(
        r'\]\((?:\./)?((?:diagrams|requirements|api|img)/[^)]+)\)',
        rf']({blob_base}\1)',
        text,
    )
    return text

def build_tripplan_block() -> str:
    raw = (TRIPPLAN_DIR / "README.md").read_text(encoding="utf-8")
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
    repo_url = "/".join(["https://github.com", USER, "TripPlan"])

    return (
        "<details>\n"
        "<summary><h3>📱 1. TripPlan — система планирования путешествий (Дипломный проект)</h3></summary>\n\n"
        f"{body}\n\n"
        f"🚀 [Открыть репозиторий TripPlan целиком]({repo_url})\n"
        "</details>"
    )

def extract_section_intro(rel_readme: str) -> str:
    path = SANDBOX_DIR / rel_readme
    if not path.exists():
        return ""
    lines = path.read_text(encoding="utf-8").splitlines()
    intro = []
    for line in lines:
        s = line.strip()
        if s.startswith("# "):
            continue
        if s == "---" or s.startswith("|") or s.startswith("## "):
            break
        if s:
            intro.append(s)
    return " ".join(intro)

def build_sandbox_block() -> str:
    base_tree = "/".join(["https://github.com", USER, "SA-Engineering-Sandbox", "tree", "main"]) + "/"
    repo_url = "/".join(["https://github.com", USER, "SA-Engineering-Sandbox"])

    sections = [
        ("requirements", "📐 1. Анализ и проектирование требований", "requirements/README.md"),
        ("diagrams", "🔄 2. Диаграммы и моделирование процессов (BPMN, IDEF0, UML)", "diagrams/README.md"),
        ("architecture/video-hosting", "🏗️ 3. Проектирование архитектуры систем (Видеохостинг до 50 ГБ)", "architecture/video-hosting/README.md"),
        ("api", "🌐 4. Проектирование и тестирование API (OpenAPI 3.0 и Postman)", "api/README.md"),
        ("db", "🗄️ 5. Базы данных и SQL-аналитика (PostgreSQL)", "db/README.md"),
        ("python", "🐍 6. Python и анализ данных (Логи, алгоритмы, Pandas)", "python/README.md"),
        ("git", "🐙 7. Git, Markdown и контроль версий (Шпаргалки)", "git/README.md"),
    ]

    cards = []
    for folder, title, readme_rel in sections:
        intro = extract_section_intro(readme_rel)
        link = base_tree + folder
        if intro:
            cards.append(f"* **[{title}]({link})** — {intro}")
        else:
            cards.append(f"* **[{title}]({link})**")

    overview = "\n\n".join(cards)
    return (
        "<details>\n"
        "<summary><h3>🛠️ 2. SA Engineering Sandbox — база инженерных артефактов</h3></summary>\n\n"
        "Систематизированная база практических кейсов, архитектурных схем, API-спецификаций, SQL/Python-скриптов и шаблонов. "
        "Нажмите на любой раздел, чтобы открыть его артефакты (каждый документ внутри разворачивается прямо на странице):\n\n"
        f"{overview}\n\n"
        f"🚀 [Открыть репозиторий SA-Engineering-Sandbox и развернуть артефакты]({repo_url})\n"
        "</details>"
    )

def replace_block(text: str, marker: str, replacement: str) -> str:
    pattern = re.compile(
        rf"(<!-- START_{marker} -->).*?(<!-- END_{marker} -->)",
        flags=re.DOTALL,
    )
    return pattern.sub(lambda m: f"{m.group(1)}\n{replacement}\n{m.group(2)}", text)

def main() -> None:
    sandbox_raw = (SANDBOX_DIR / "README.md").read_text(encoding="utf-8")
    stats_match = re.search(
        r"<!-- START_STATS_TABLE -->(.*?)<!-- END_STATS_TABLE -->",
        sandbox_raw,
        flags=re.DOTALL,
    )
    stats_table = stats_match.group(1).strip() if stats_match else ""

    projects_md = f"{build_tripplan_block()}\n\n{build_sandbox_block()}"

    readme_path = PROFILE_DIR / "README.md"
    content = readme_path.read_text(encoding="utf-8")
    content = replace_block(content, "SANDBOX_STATS", stats_table)
    content = replace_block(content, "PORTFOLIO_PROJECTS", projects_md)
    readme_path.write_text(content, encoding="utf-8")

if __name__ == "__main__":
    main()
