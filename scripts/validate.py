#!/usr/bin/env python3
"""Validate the directly installable gha-workflow-auditor repository."""

from __future__ import annotations

import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_NAME = "gha-workflow-auditor"
REQUIRED_FILES = (
    "SKILL.md",
    "agents/openai.yaml",
    "references/checklist.md",
    "README.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "LICENSE",
    ".gitignore",
    "scripts/validate.py",
    ".github/workflows/validate.yml",
)
ACTION_REF = re.compile(r"(?:uses:\s*|\buses\s*:\s*)([^\s#]+)")
FULL_SHA = re.compile(r"^[0-9a-f]{40}$")
CREDENTIAL_PATTERNS = (
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\b(?:ghp|gho|ghs|ghr|github_pat)_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{20,}\b"),
)
PLACEHOLDER_PATTERNS = (
    re.compile(r"\b(?:TODO|FIXME|XXX|CHANGE_ME|REPLACE_ME)\b"),
    re.compile(r"\b(?:your|my)[-_](?:token|secret|password)\b", re.I),
)


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def load_yaml(path: Path, errors: list[str]):
    try:
        import yaml  # type: ignore[import-not-found]
    except ImportError:
        fail(errors, "PyYAML is required to parse YAML files (install it with: python3 -m pip install PyYAML)")
        return None
    try:
        # BaseLoader keeps YAML 1.1's on key from becoming a boolean.
        return yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
    except (OSError, yaml.YAMLError) as exc:
        fail(errors, f"{path.relative_to(ROOT)}: invalid YAML ({exc})")
        return None


def validate_frontmatter(errors: list[str]) -> None:
    path = ROOT / "SKILL.md"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        fail(errors, f"SKILL.md: cannot read ({exc})")
        return
    if not text.startswith("---\n"):
        fail(errors, "SKILL.md: frontmatter must start with ---")
        return
    closing = text.find("\n---\n", 4)
    if closing < 0:
        fail(errors, "SKILL.md: frontmatter must have a closing ---")
        return
    try:
        import yaml  # type: ignore[import-not-found]

        metadata = yaml.safe_load(text[4:closing])
    except ImportError as exc:
        fail(errors, f"SKILL.md: PyYAML is required for frontmatter validation ({exc})")
        return
    except yaml.YAMLError as exc:
        fail(errors, f"SKILL.md: frontmatter is not valid YAML ({exc})")
        return
    if not isinstance(metadata, dict):
        fail(errors, "SKILL.md: frontmatter must be a mapping")
        return
    if metadata.get("name") != SKILL_NAME:
        fail(errors, f"SKILL.md: name must be {SKILL_NAME!r}")
    description = metadata.get("description")
    if not isinstance(description, str) or not description.strip():
        fail(errors, "SKILL.md: description must be a non-empty string")
    elif len(description) > 1024:
        fail(errors, "SKILL.md: description must be at most 1024 characters")


def validate_metadata(errors: list[str]) -> None:
    path = ROOT / "agents/openai.yaml"
    data = load_yaml(path, errors)
    if not isinstance(data, dict):
        return
    interface = data.get("interface")
    if not isinstance(interface, dict):
        fail(errors, "agents/openai.yaml: interface must be a mapping")
        return
    expected = {
        "display_name": "GHA Workflow Auditor",
        "short_description": "Audit GitHub Actions security, reliability, and cost",
    }
    for key, value in expected.items():
        if interface.get(key) != value:
            fail(errors, f"agents/openai.yaml: interface.{key} does not match the published metadata")
    prompt = interface.get("default_prompt")
    if not isinstance(prompt, str) or SKILL_NAME not in prompt:
        fail(errors, "agents/openai.yaml: interface.default_prompt must invoke the published skill name")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    required_readme_strings = (
        SKILL_NAME,
        f"~/.codex/skills/{SKILL_NAME}",
        f"${SKILL_NAME}",
        "SKILL.md",
        "agents/openai.yaml",
    )
    for required in required_readme_strings:
        if required not in readme:
            fail(errors, f"README.md: missing installation or invocation reference: {required}")


def validate_references(errors: list[str]) -> None:
    markdown_paths = (ROOT / "SKILL.md", ROOT / "README.md", ROOT / "CONTRIBUTING.md", ROOT / "SECURITY.md")
    link_pattern = re.compile(r"\[[^]]+\]\(([^)]+)\)")
    for source in markdown_paths:
        text = source.read_text(encoding="utf-8")
        for target in link_pattern.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_path = (source.parent / target.split("#", 1)[0]).resolve()
            if not target_path.is_relative_to(ROOT) or not target_path.exists():
                fail(errors, f"{source.relative_to(ROOT)}: referenced path does not exist: {target}")


def validate_workflows(errors: list[str]) -> None:
    workflow_dir = ROOT / ".github/workflows"
    workflow_paths = sorted((*workflow_dir.glob("*.yml"), *workflow_dir.glob("*.yaml")))
    if not workflow_paths:
        fail(errors, ".github/workflows: no validation workflow found")
    for path in workflow_paths:
        data = load_yaml(path, errors)
        if not isinstance(data, dict):
            continue
        if not isinstance(data.get("jobs"), dict) or not data["jobs"]:
            fail(errors, f"{path.relative_to(ROOT)}: jobs must be a non-empty mapping")
        for match in ACTION_REF.finditer(path.read_text(encoding="utf-8")):
            reference = match.group(1)
            if "@" not in reference:
                fail(errors, f"{path.relative_to(ROOT)}: action reference lacks @SHA: {reference}")
                continue
            action, revision = reference.rsplit("@", 1)
            if "/" not in action or not FULL_SHA.fullmatch(revision):
                fail(errors, f"{path.relative_to(ROOT)}: action must use a full 40-hex SHA: {reference}")


def validate_text_safety(errors: list[str]) -> None:
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.relative_to(ROOT).parts:
            continue
        # The validator contains the detection patterns as code, not credentials
        # or unfinished project content.
        if path == Path(__file__).resolve():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for pattern in CREDENTIAL_PATTERNS:
            if pattern.search(text):
                fail(errors, f"{path.relative_to(ROOT)}: credential-like material detected")
                break
        for pattern in PLACEHOLDER_PATTERNS:
            if pattern.search(text):
                fail(errors, f"{path.relative_to(ROOT)}: unfinished placeholder detected")
                break


def main() -> int:
    errors: list[str] = []
    for relative in REQUIRED_FILES:
        if not (ROOT / relative).is_file():
            fail(errors, f"missing required file: {relative}")
    if (ROOT / ".codex-plugin/plugin.json").exists():
        fail(errors, ".codex-plugin/plugin.json must not be present in this direct-install skill repository")
    validate_frontmatter(errors)
    validate_metadata(errors)
    validate_references(errors)
    validate_workflows(errors)
    validate_text_safety(errors)
    if errors:
        print("Validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print(f"Validated {SKILL_NAME}: required files, metadata, references, YAML, immutable actions, and text safety")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
