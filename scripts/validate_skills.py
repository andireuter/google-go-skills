"""Check the Agent Skills format and this collection's supporting files."""

import re
from pathlib import Path

import strictyaml as yaml
from skills_ref import validate
from skills_ref.parser import parse_frontmatter

ROOT = Path(__file__).resolve().parents[1]


def check_skill(folder: Path) -> list[str]:
    instructions = folder / "SKILL.md"
    if not instructions.is_file():
        return ["Missing SKILL.md"]
    errors = validate(folder)
    if errors:
        return errors

    _, body = parse_frontmatter(instructions.read_text(encoding="utf-8"))
    if not body:
        errors.append("SKILL.md has no instructions")
    for link in re.findall(r"\]\((?:\./)?(references/[^)#]+)", body):
        target = (folder / link).resolve()
        if not target.is_relative_to(folder) or not target.is_file():
            errors.append(f"Missing or out-of-skill reference: {link}")

    metadata = folder / "agents/openai.yaml"
    if not metadata.is_file():
        errors.append("Missing agents/openai.yaml")
        return errors
    try:
        data = yaml.load(metadata.read_text(encoding="utf-8")).data
    except yaml.YAMLError as exc:
        return errors + [f"Invalid agents/openai.yaml: {exc}"]
    interface = data.get("interface") if isinstance(data, dict) else None
    if not isinstance(interface, dict):
        return errors + ["Missing interface in agents/openai.yaml"]
    for field in ("display_name", "short_description", "default_prompt"):
        value = interface.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"Missing or empty interface.{field}")
        elif field == "default_prompt" and not re.search(
            rf"\${re.escape(folder.name)}(?![\w-])", value
        ):
            errors.append(f"Default prompt should mention ${folder.name}")
    return errors


def main() -> None:
    folders = sorted(path for path in (ROOT / "skills").iterdir() if path.is_dir())
    if not folders:
        raise SystemExit("No skill directories found")

    errors = []
    for folder in folders:
        errors.extend(f"{folder.name}: {error}" for error in check_skill(folder))

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    documented = set(re.findall(r"\]\(skills/([^/]+)/SKILL\.md\)", readme))
    actual = {folder.name for folder in folders}
    for name in sorted(actual - documented):
        errors.append(f"README.md is missing a link to {name}")
    for name in sorted(documented - actual):
        errors.append(f"README.md links to unknown skill {name}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Validated {len(folders)} skills.")


if __name__ == "__main__":
    main()
