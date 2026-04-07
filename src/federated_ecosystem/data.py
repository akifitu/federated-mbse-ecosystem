"""Load ecosystem manifest data."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List


HubRecord = Dict[str, Any]


def load_hubs(manifest_path: Path | str) -> List[HubRecord]:
    """Load the ecosystem hub manifest."""
    return json.loads(Path(manifest_path).read_text(encoding="utf-8"))
