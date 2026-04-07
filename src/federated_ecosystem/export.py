"""Export ecosystem-level outputs."""

from __future__ import annotations

from csv import DictWriter
from html import escape
from pathlib import Path
from typing import Iterable, Mapping

from .validate import EcosystemResult


def export_reports(result: EcosystemResult, export_dir: Path | str) -> None:
    """Write ecosystem-level summary artifacts."""
    export_path = Path(export_dir)
    export_path.mkdir(parents=True, exist_ok=True)
    _write_text(export_path / "ecosystem-summary.md", _render_summary_markdown(result))
    _write_csv(export_path / "hub-inventory.csv", result.hub_rows)
    _write_csv(export_path / "topology-inventory.csv", result.topology_rows)
    _write_text(export_path / "ecosystem-dashboard.html", _render_dashboard_html(result))


def _write_text(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def _write_csv(path: Path, rows: Iterable[Mapping[str, str]]) -> None:
    row_list = list(rows)
    if not row_list:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = DictWriter(handle, fieldnames=list(row_list[0].keys()))
        writer.writeheader()
        writer.writerows(row_list)


def _render_summary_markdown(result: EcosystemResult) -> str:
    summary = result.summary
    hubs = "\n".join(
        f"- {row['title']} ({row['repo_name']}) | descendants: {row['discovered_descendant_nodes']}"
        for row in result.hub_rows
    ) or "- None"
    errors = "\n".join(f"- {item}" for item in result.errors) or "- None"
    warnings = "\n".join(f"- {item}" for item in result.warnings) or "- None"
    return (
        "# Ecosystem Summary\n\n"
        f"- Direct hubs: {summary['direct_hub_count']}\n"
        f"- Descendant nodes discovered: {summary['descendant_node_count']}\n"
        f"- Total repository nodes: {summary['total_repository_nodes']}\n"
        f"- Hub types: {summary['hub_type_count']}\n"
        f"- Errors: {summary['error_count']}\n"
        f"- Warnings: {summary['warning_count']}\n\n"
        "## Hub Inventory\n\n"
        f"{hubs}\n\n"
        "## Errors\n\n"
        f"{errors}\n\n"
        "## Warnings\n\n"
        f"{warnings}\n"
    )


def _render_dashboard_html(result: EcosystemResult) -> str:
    summary = result.summary
    cards = [
        ("Direct Hubs", str(summary["direct_hub_count"])),
        ("Descendants", str(summary["descendant_node_count"])),
        ("Repository Nodes", str(summary["total_repository_nodes"])),
        ("Validation Errors", str(summary["error_count"])),
    ]
    card_html = "\n".join(
        f"<article class=\"card\"><span>{escape(label)}</span><strong>{escape(value)}</strong></article>"
        for label, value in cards
    )
    hub_table = _render_table(
        result.hub_rows,
        ["title", "repo_name", "hub_type", "status", "discovered_descendant_nodes"],
        "No hubs available.",
    )
    topology_table = _render_table(
        result.topology_rows,
        ["title", "local_path", "hub_type", "descendant_nodes", "capability_summary"],
        "No topology data available.",
    )
    warnings = "".join(f"<li>{escape(item)}</li>" for item in (result.warnings or ["None"]))
    errors = "".join(f"<li>{escape(item)}</li>" for item in (result.errors or ["None"]))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Federated MBSE Ecosystem</title>
  <style>
    :root {{
      --bg: #edf2f1;
      --panel: rgba(255,255,255,0.9);
      --ink: #1b2928;
      --muted: #607270;
      --accent: #0f766e;
      --line: rgba(27,41,40,0.12);
      --shadow: 0 18px 40px rgba(27, 41, 40, 0.08);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "Avenir Next", "Segoe UI", sans-serif;
      color: var(--ink);
      background: linear-gradient(180deg, #f2f8f7, #e1ecea);
    }}
    main {{
      width: min(1160px, calc(100% - 28px));
      margin: 0 auto;
      padding: 28px 0 54px;
    }}
    .hero, section, .card {{
      background: var(--panel);
      border: 1px solid var(--line);
      box-shadow: var(--shadow);
      border-radius: 24px;
    }}
    .hero {{
      padding: 28px;
      background: linear-gradient(135deg, rgba(15,118,110,0.95), rgba(30,64,175,0.95));
      color: #f6fffe;
    }}
    h1, h2 {{
      margin: 0 0 12px;
      font-family: "Georgia", serif;
    }}
    .metrics {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 16px;
      margin: 18px 0;
    }}
    .card {{
      padding: 20px;
      min-height: 116px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }}
    .card span {{
      color: var(--muted);
      text-transform: uppercase;
      font-size: 0.84rem;
      letter-spacing: 0.07em;
    }}
    .card strong {{
      color: var(--accent);
      font-size: 1.9rem;
    }}
    .grid {{
      display: grid;
      grid-template-columns: 1fr;
      gap: 18px;
    }}
    section {{
      padding: 22px;
      overflow: hidden;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.94rem;
    }}
    th, td {{
      text-align: left;
      padding: 10px 12px;
      border-bottom: 1px solid var(--line);
      vertical-align: top;
    }}
    th {{
      color: var(--muted);
      text-transform: uppercase;
      font-size: 0.8rem;
      letter-spacing: 0.06em;
    }}
    ul {{
      margin: 0;
      padding-left: 20px;
    }}
  </style>
</head>
<body>
  <main>
    <section class="hero">
      <h1>Federated MBSE Ecosystem</h1>
      <p>Top-level systems engineering ecosystem linking program governance, MBSE model registry, and release-readiness hubs into one layered portfolio.</p>
    </section>
    <div class="metrics">{card_html}</div>
    <div class="grid">
      <section>
        <h2>Direct Hubs</h2>
        {hub_table}
      </section>
      <section>
        <h2>Topology Inventory</h2>
        {topology_table}
      </section>
      <section>
        <h2>Warnings</h2>
        <ul>{warnings}</ul>
      </section>
      <section>
        <h2>Errors</h2>
        <ul>{errors}</ul>
      </section>
    </div>
  </main>
</body>
</html>
"""


def _render_table(rows: Iterable[Mapping[str, str]], columns: list[str], empty_message: str) -> str:
    row_list = list(rows)
    if not row_list:
        return f"<p>{escape(empty_message)}</p>"
    header_html = "".join(f"<th>{escape(column.replace('_', ' '))}</th>" for column in columns)
    body_html = []
    for row in row_list:
        body_html.append(
            "<tr>" + "".join(f"<td>{escape(str(row.get(column, '')))}</td>" for column in columns) + "</tr>"
        )
    return f"<table><thead><tr>{header_html}</tr></thead><tbody>{''.join(body_html)}</tbody></table>"
