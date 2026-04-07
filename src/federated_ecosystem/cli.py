"""CLI for the federated ecosystem."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from .data import load_hubs
from .export import export_reports
from .validate import analyze_hubs


def build_parser() -> argparse.ArgumentParser:
    """Build the command line parser."""
    parser = argparse.ArgumentParser(
        prog="federated-ecosystem",
        description="Validate the ecosystem umbrella repo and export topology artifacts.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    build_parser_cmd = subparsers.add_parser("build", help="Validate hubs and export ecosystem reports.")
    build_parser_cmd.add_argument("--manifest", default="data/ecosystem_hubs.json", help="Path to the ecosystem manifest.")
    build_parser_cmd.add_argument("--repo-root", default=".", help="Root path of the ecosystem repository.")
    build_parser_cmd.add_argument("--export-dir", help="Directory where reports should be written.")
    return parser


def run(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return an exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "build":
        result = analyze_hubs(load_hubs(Path(args.manifest)), Path(args.repo_root))
        _print_summary(result)
        if args.export_dir:
            export_reports(result, Path(args.export_dir))
            print(f"Reports exported to: {args.export_dir}")
        return 1 if result.errors else 0

    parser.error("Unknown command.")
    return 2


def _print_summary(result) -> None:
    summary = result.summary
    print("Ecosystem summary")
    print(f"  Direct hubs: {summary['direct_hub_count']}")
    print(f"  Descendant nodes discovered: {summary['descendant_node_count']}")
    print(f"  Total repository nodes: {summary['total_repository_nodes']}")
    print(f"  Hub types: {summary['hub_type_count']}")
    print(f"  Errors: {summary['error_count']}")
    print(f"  Warnings: {summary['warning_count']}")
    if result.errors:
        print("Validation errors:")
        for item in result.errors:
            print(f"  - {item}")
    if result.warnings:
        print("Validation warnings:")
        for item in result.warnings:
            print(f"  - {item}")


if __name__ == "__main__":
    raise SystemExit(run())
