#!/usr/bin/env python3
"""Validate a SKILL.md against the Agent Skills frontmatter standard.

Accepts the standard fields: name, description, license, allowed-tools,
metadata, disable-model-invocation, user-invocable, disable-slash-command.
"""

import re
import sys
from pathlib import Path

import yaml

MAX_SKILL_NAME_LENGTH = 64
ALLOWED_PROPERTIES = {
    "name", "description", "license", "allowed-tools", "metadata",
    "disable-model-invocation", "user-invocable", "disable-slash-command",
}
BOOLEAN_FIELDS = {"disable-model-invocation", "user-invocable", "disable-slash-command"}


def validate_codex_policy(skill_path, frontmatter):
    """Keep the frontmatter invocation policy consistent with Codex metadata."""
    manual = frontmatter.get("disable-model-invocation") is True

    metadata_path = skill_path / "agents" / "openai.yaml"
    if not metadata_path.exists():
        return False, "Codex metadata not found at agents/openai.yaml"
    try:
        metadata = yaml.safe_load(metadata_path.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        return False, f"Invalid YAML in agents/openai.yaml: {e}"
    if not isinstance(metadata, dict):
        return False, "agents/openai.yaml must be a YAML dictionary"

    interface = metadata.get("interface")
    policy = metadata.get("policy", {})
    if not manual:
        if not isinstance(policy, dict) or policy.get("allow_implicit_invocation", True) is not True:
            return False, "Automatic skills must allow implicit invocation"
    elif not isinstance(policy, dict) or policy.get("allow_implicit_invocation") is not False:
        return False, (
            "agents/openai.yaml must set policy.allow_implicit_invocation: false "
            "when disable-model-invocation is true"
        )
    if not isinstance(interface, dict) or any(
        not isinstance(interface.get(key), str) or not interface[key].strip()
        for key in ("display_name", "short_description", "default_prompt")
    ):
        return False, "Metadata needs a display name, short description and default prompt"
    if not re.search(r"\$" + re.escape(frontmatter["name"]) + r"(?![a-z0-9-])", interface["default_prompt"]):
        return False, "Default prompt must reference the skill name"
    return True, None


def validate_skill(skill_path):
    skill_path = Path(skill_path)
    skill_md = skill_path / "SKILL.md"
    if not skill_md.exists():
        return False, "SKILL.md not found"

    content = skill_md.read_text(encoding="utf-8")
    if not content.startswith("---"):
        return False, "No YAML frontmatter found"

    match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
    if not match:
        return False, "Invalid frontmatter format"

    try:
        frontmatter = yaml.safe_load(match.group(1))
        if not isinstance(frontmatter, dict):
            return False, "Frontmatter must be a YAML dictionary"
    except yaml.YAMLError as e:
        return False, f"Invalid YAML in frontmatter: {e}"

    unexpected = set(frontmatter) - ALLOWED_PROPERTIES
    if unexpected:
        allowed = ", ".join(sorted(ALLOWED_PROPERTIES))
        return False, f"Unexpected key(s) in SKILL.md frontmatter: {', '.join(sorted(unexpected))}. Allowed: {allowed}"

    if "name" not in frontmatter:
        return False, "Missing 'name' in frontmatter"
    if "description" not in frontmatter:
        return False, "Missing 'description' in frontmatter"

    name = frontmatter.get("name", "")
    if not isinstance(name, str):
        return False, f"Name must be a string, got {type(name).__name__}"
    name = name.strip()
    if not name:
        return False, "Name must not be empty"
    if not re.match(r"^[a-z0-9-]+$", name):
        return False, f"Name '{name}' should be hyphen-case (lowercase letters, digits, and hyphens only)"
    if name.startswith("-") or name.endswith("-") or "--" in name:
        return False, f"Name '{name}' cannot start/end with hyphen or contain consecutive hyphens"
    if len(name) > MAX_SKILL_NAME_LENGTH:
        return False, f"Name is too long ({len(name)}). Maximum is {MAX_SKILL_NAME_LENGTH}"

    description = frontmatter.get("description", "")
    if not isinstance(description, str):
        return False, f"Description must be a string, got {type(description).__name__}"
    description = description.strip()
    if not description:
        return False, "Description must not be empty"
    if "<" in description or ">" in description:
        return False, "Description cannot contain angle brackets (< or >)"
    if len(description) > 1024:
        return False, f"Description is too long ({len(description)}). Maximum is 1024"

    for field in BOOLEAN_FIELDS:
        if field in frontmatter and not isinstance(frontmatter[field], bool):
            return False, f"'{field}' must be a boolean"

    if skill_path.resolve().name != name:
        return False, "Skill name must match directory"
    valid, message = validate_codex_policy(skill_path, frontmatter)
    if not valid:
        return valid, message

    return True, "Skill is valid!"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python quick_validate.py <skill_directory>")
        sys.exit(1)
    valid, message = validate_skill(sys.argv[1])
    print(message)
    sys.exit(0 if valid else 1)
