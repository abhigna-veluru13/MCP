from __future__ import annotations

from pathlib import Path
from typing import List, Dict, Optional


BASE_DIR = "C:/Users/veluchow/Downloads/icons/icons"


class IconServiceError(Exception):
    """Raised when the icon service cannot initialize correctly."""


def _normalize_path(path: Path) -> str:
    return path.as_posix()


def _build_icon_id(file_name: str) -> str:
    return Path(file_name).stem.lower()


def _build_icon_name(icon_id: str) -> str:
    normalized = icon_id.replace("_", " ").replace("-", " ")
    return normalized.title()


def _build_acronym(value: str) -> str:
    parts = [part for part in value.replace("-", "_").split("_") if part]
    return "".join(part[0] for part in parts).lower()


def _scan_icons(base_dir: str) -> List[Dict[str, str]]:
    root = Path(base_dir)

    if not root.exists() or not root.is_dir():
        raise IconServiceError(f"Icons folder not found: {base_dir}")

    icons: List[Dict[str, str]] = []

    for file_path in sorted(root.rglob("*.svg")):
        if not file_path.is_file():
            continue

        file_name = file_path.name
        icon_id = _build_icon_id(file_name)
        relative_path = _normalize_path(file_path.relative_to(root))

        icons.append(
            {
                "id": icon_id,
                "name": _build_icon_name(icon_id),
                "file_name": file_name,
                "path": relative_path,
            }
        )

    return icons


class IconService:
    def __init__(self, base_dir: str = BASE_DIR) -> None:
        self.base_dir = base_dir.replace("\\", "/")
        self._icons = _scan_icons(self.base_dir)

    def list_oci_icons(self, query: Optional[str] = None) -> List[Dict[str, str]]:
        if not query:
            return self._icons

        needle = query.strip().lower()
        if not needle:
            return self._icons

        return [
            icon
            for icon in self._icons
            if needle in icon["id"].lower()
            or needle in icon["name"].lower()
            or needle in icon["file_name"].lower()
        ]

    def get_oci_icon_svg(self, icon_id: str) -> Dict[str, str]:
        query = icon_id.strip()
        if not query:
            return {"error": "Icon '' not found"}

        needle = query.lower()

        exact_match = next(
            (
                icon
                for icon in self._icons
                if icon["id"].lower() == needle
                or Path(icon["file_name"]).stem.lower() == needle
            ),
            None,
        )

        partial_match = next(
            (
                icon
                for icon in self._icons
                if needle in icon["id"].lower()
                or needle in icon["name"].lower()
                or needle in icon["file_name"].lower()
            ),
            None,
        )

        acronym_match = next(
            (
                icon
                for icon in self._icons
                if _build_acronym(icon["id"]) == needle
                or _build_acronym(Path(icon["file_name"]).stem) == needle
            ),
            None,
        )

        matched_icon = exact_match or partial_match or acronym_match
        if not matched_icon:
            return {"error": f"Icon '{icon_id}' not found"}

        icon_path = Path(self.base_dir) / matched_icon["path"]

        try:
            svg_content = icon_path.read_text(encoding="utf-8")
        except OSError:
            return {"error": f"Icon '{icon_id}' not found"}

        return {
            "id": matched_icon["id"],
            "file_name": matched_icon["file_name"],
            "svg_content": svg_content,
        }


icon_service = IconService()