#!/usr/bin/env python3
"""Validate an Agent Skill directory against agentskills.io frontmatter rules."""

from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - stdlib fallback for simple frontmatter
    yaml = None


ALLOWED_PROPERTIES = {
    "name",
    "description",
    "license",
    "allowed-tools",
    "metadata",
    "compatibility",
}

FRONTMATTER_RE = re.compile(r"^---\r?\n(.*?)\r?\n---\r?\n?", re.DOTALL)
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def _parse_frontmatter(text: str) -> dict:
    match = FRONTMATTER_RE.match(text)
    if not match:
        raise ValueError("SKILL.md must start with YAML frontmatter delimited by ---")

    raw = match.group(1)
    if yaml is not None:
        data = yaml.safe_load(raw)
    else:
        data = _parse_simple_yaml(raw)

    if not isinstance(data, dict):
        raise ValueError("Frontmatter must be a YAML mapping")
    return data


def _parse_simple_yaml(raw: str) -> dict:
    """Minimal fallback parser for flat keys and a shallow metadata map."""
    result: dict = {}
    metadata: dict[str, str] = {}
    in_metadata = False

    for line_number, line in enumerate(raw.splitlines(), start=1):
        if not line.strip() or line.strip().startswith("#"):
            continue

        if line.startswith(" ") or line.startswith("\t"):
            if not in_metadata:
                raise ValueError(
                    f"Line {line_number}: nested values require PyYAML "
                    "(pip install pyyaml) or use flat frontmatter"
                )
            key, sep, value = line.strip().partition(":")
            if not sep:
                raise ValueError(f"Line {line_number}: expected 'key: value' under metadata")
            metadata[key.strip()] = value.strip().strip("\"'")
            continue

        in_metadata = False
        key, sep, value = line.partition(":")
        if not sep:
            raise ValueError(f"Line {line_number}: expected 'key: value'")
        key = key.strip()
        value = value.strip().strip("\"'")
        if key == "metadata":
            in_metadata = True
            result["metadata"] = metadata
            continue
        result[key] = value

    if "metadata" in result:
        result["metadata"] = metadata
    return result


def validate_skill(skill_path: Path) -> None:
    if not skill_path.is_dir():
        raise ValueError(f"Not a directory: {skill_path}")

    skill_md = skill_path / "SKILL.md"
    if not skill_md.is_file():
        raise ValueError("SKILL.md not found")

    content = skill_md.read_text(encoding="utf-8")
    frontmatter = _parse_frontmatter(content)

    unexpected = set(frontmatter) - ALLOWED_PROPERTIES
    if unexpected:
        allowed = ", ".join(sorted(ALLOWED_PROPERTIES))
        raise ValueError(
            f"Unexpected frontmatter key(s): {', '.join(sorted(unexpected))}. "
            f"Allowed: {allowed}"
        )

    if "name" not in frontmatter:
        raise ValueError("Missing required field: name")
    if "description" not in frontmatter:
        raise ValueError("Missing required field: description")

    name = frontmatter["name"]
    if not isinstance(name, str) or not name.strip():
        raise ValueError("name must be a non-empty string")
    name = name.strip()
    if len(name) > 64:
        raise ValueError(f"name is too long ({len(name)} > 64)")
    if not NAME_RE.fullmatch(name):
        raise ValueError(
            "name must be lowercase alphanumeric with single hyphens only "
            "(no leading/trailing/consecutive hyphens)"
        )
    if name != skill_path.name:
        raise ValueError(
            f"name '{name}' must match directory name '{skill_path.name}'"
        )

    description = frontmatter["description"]
    if not isinstance(description, str) or not description.strip():
        raise ValueError("description must be a non-empty string")
    description = description.strip()
    if len(description) > 1024:
        raise ValueError(f"description is too long ({len(description)} > 1024)")
    if "<" in description or ">" in description:
        raise ValueError("description must not contain angle brackets (< or >)")

    compatibility = frontmatter.get("compatibility")
    if compatibility is not None:
        if not isinstance(compatibility, str):
            raise ValueError("compatibility must be a string")
        if not (1 <= len(compatibility) <= 500):
            raise ValueError("compatibility must be 1–500 characters when set")

    metadata = frontmatter.get("metadata")
    if metadata is not None:
        if not isinstance(metadata, dict):
            raise ValueError("metadata must be a mapping of strings")
        for key, value in metadata.items():
            if not isinstance(key, str) or not isinstance(value, str):
                raise ValueError("metadata keys and values must be strings")


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: validate_skill.py <skill_directory>", file=sys.stderr)
        return 2

    skill_path = Path(argv[1]).resolve()
    try:
        validate_skill(skill_path)
    except ValueError as exc:
        print(f"Invalid: {exc}", file=sys.stderr)
        return 1

    print(f"Valid: {skill_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
