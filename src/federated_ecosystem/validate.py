"""Validation and topology analysis for the federated ecosystem."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Mapping, Sequence


VALID_STATUSES = {"built", "planned", "in_progress"}
REQUIRED_FIELDS = {
    "id",
    "title",
    "repo_name",
    "local_path",
    "github_url",
    "hub_type",
    "status",
    "expected_descendant_nodes",
    "capability_summary",
}


@dataclass
class EcosystemResult:
    errors: List[str]
    warnings: List[str]
    summary: Dict[str, Any]
    hub_rows: List[Dict[str, str]]
    topology_rows: List[Dict[str, str]]


def analyze_hubs(hubs: Sequence[Mapping[str, Any]], repo_root: Path | str) -> EcosystemResult:
    """Validate direct hubs and count descendants recursively."""
    errors: List[str] = []
    warnings: List[str] = []
    repo_root_path = Path(repo_root)
    registered = _load_submodule_paths(repo_root_path / ".gitmodules")
    _check_duplicate_ids(hubs, errors)

    hub_rows: List[Dict[str, str]] = []
    topology_rows: List[Dict[str, str]] = []
    descendant_total = 0

    for hub in hubs:
        if not _validate_hub(hub, repo_root_path, registered, errors):
            continue
        local_path = repo_root_path / hub["local_path"]
        discovered_descendants = _count_descendants(local_path)
        if discovered_descendants != hub["expected_descendant_nodes"]:
            warnings.append(
                f"{hub['id']}: expected {hub['expected_descendant_nodes']} descendants but found {discovered_descendants}."
            )
        descendant_total += discovered_descendants
        hub_rows.append(
            {
                "id": hub["id"],
                "title": hub["title"],
                "repo_name": hub["repo_name"],
                "hub_type": hub["hub_type"],
                "status": hub["status"],
                "expected_descendant_nodes": str(hub["expected_descendant_nodes"]),
                "discovered_descendant_nodes": str(discovered_descendants),
                "github_url": hub["github_url"],
            }
        )
        topology_rows.append(
            {
                "title": hub["title"],
                "local_path": hub["local_path"],
                "hub_type": hub["hub_type"],
                "descendant_nodes": str(discovered_descendants),
                "capability_summary": hub["capability_summary"],
            }
        )

    summary = {
        "direct_hub_count": len(hub_rows),
        "descendant_node_count": descendant_total,
        "total_repository_nodes": len(hub_rows) + descendant_total,
        "hub_type_count": len({row["hub_type"] for row in hub_rows}),
        "error_count": len(errors),
        "warning_count": len(warnings),
    }
    return EcosystemResult(errors, warnings, summary, hub_rows, topology_rows)


def _check_duplicate_ids(hubs: Sequence[Mapping[str, Any]], errors: List[str]) -> None:
    seen = set()
    for hub in hubs:
        hub_id = hub.get("id")
        if hub_id in seen:
            errors.append(f"duplicate hub id '{hub_id}' detected.")
        seen.add(hub_id)


def _validate_hub(
    hub: Mapping[str, Any],
    repo_root: Path,
    registered: set[str],
    errors: List[str],
) -> bool:
    hub_id = str(hub.get("id", "<missing-id>"))
    missing = sorted(field for field in REQUIRED_FIELDS if hub.get(field) in ("", None, []))
    if missing:
        errors.append(f"{hub_id}: missing required fields: {', '.join(missing)}.")
        return False
    if hub["status"] not in VALID_STATUSES:
        errors.append(f"{hub_id}: invalid status '{hub['status']}'.")
    if not str(hub["github_url"]).startswith("https://github.com/akifitu/"):
        errors.append(f"{hub_id}: github_url must point to the akifitu account.")
    if not str(hub["github_url"]).endswith(f"/{hub['repo_name']}"):
        errors.append(f"{hub_id}: github_url must end with '/{hub['repo_name']}'.")
    if Path(hub["local_path"]).name != hub["repo_name"]:
        errors.append(f"{hub_id}: local_path name must match repo_name.")
    if registered and hub["local_path"] not in registered:
        errors.append(f"{hub_id}: local_path is not registered in .gitmodules.")
    local_path = repo_root / hub["local_path"]
    if not local_path.exists():
        errors.append(f"{hub_id}: local_path '{hub['local_path']}' does not exist.")
        return False
    if not (local_path / "README.md").exists():
        errors.append(f"{hub_id}: subrepository is missing README.md.")
    return True


def _load_submodule_paths(gitmodules_path: Path) -> set[str]:
    if not gitmodules_path.exists():
        return set()
    return {
        line.strip().removeprefix("path = ").strip()
        for line in gitmodules_path.read_text(encoding="utf-8").splitlines()
        if line.strip().startswith("path = ")
    }


def _count_descendants(repo_path: Path) -> int:
    gitmodules_path = repo_path / ".gitmodules"
    if not gitmodules_path.exists():
        return 0
    descendant_paths = _load_submodule_paths(gitmodules_path)
    total = len(descendant_paths)
    for relative_path in descendant_paths:
        child_path = repo_path / relative_path
        if child_path.exists():
            total += _count_descendants(child_path)
    return total
