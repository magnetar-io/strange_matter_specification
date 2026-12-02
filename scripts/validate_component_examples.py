"""Validate generated V4 examples against the self-contained component library."""

import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "Component_Schema" / "v4"
LIBRARY = BASE / "Component_Types" / "StrangeMatter" / "component-type-library.schema.json"
EXAMPLES = BASE / "examples"


def main():
    schema = json.loads(LIBRARY.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = []
    files = sorted(EXAMPLES.rglob("*.json"))
    for path in files:
        instance = json.loads(path.read_text(encoding="utf-8"))
        for error in validator.iter_errors(instance):
            location = "/".join(str(part) for part in error.absolute_path)
            errors.append(f"{path.relative_to(ROOT)}:{location}: {error.message}")
    if errors:
        for error in errors:
            print(error)
        raise SystemExit(f"{len(errors)} validation errors")
    print(f"Validated {len(files)} full V4 examples")


if __name__ == "__main__":
    main()
