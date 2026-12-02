"""Expand compact V4 example records using the current header and type library."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "Component_Schema" / "v4"
HEADER = BASE / "Header_Schema" / "component_v4.schema.json"
TYPES = BASE / "Component_Types" / "StrangeMatter" / "component-type-library.jsonl"
EXAMPLES = BASE / "examples"
SOURCE = EXAMPLES / "example-library.jsonl"


def shape(schema, definitions):
    if "$ref" in schema:
        ref = schema["$ref"]
        if not ref.startswith("#/$defs/"):
            raise ValueError(f"Unexpected header reference: {ref}")
        return shape(definitions[ref.removeprefix("#/$defs/")], definitions)
    if "properties" in schema:
        return {key: shape(value, definitions) for key, value in schema["properties"].items()}
    branches = schema.get("oneOf", []) + schema.get("anyOf", [])
    objects = [shape(branch, definitions) for branch in branches]
    objects = [item for item in objects if isinstance(item, dict)]
    if objects:
        result = {}
        for item in objects:
            result.update(item)
        return result
    if "object" in schema.get("type", []):
        return {}
    return None


def merge(base, changes):
    if not isinstance(base, dict) or not isinstance(changes, dict):
        return changes
    result = dict(base)
    for key, value in changes.items():
        if key not in base:
            raise ValueError(f"Unknown provenance field: {key}")
        result[key] = merge(base[key], value)
    return result


def build():
    header = json.loads(HEADER.read_text(encoding="utf-8"))
    type_rows = [json.loads(line) for line in TYPES.read_text(encoding="utf-8").splitlines()]
    for row in type_rows:
        if row.get("HeaderSchemaVersion") != header["version"]:
            raise ValueError(f"Type {row['ComponentType']} uses a different header version")
    type_versions = {row["ComponentType"]: row["SchemaVersion"] for row in type_rows}
    instance_schema = header["$defs"]["Instance"]
    fields = instance_schema["properties"]
    required = set(instance_schema["required"])
    provenance = shape(header["$defs"]["Provenance"], header["$defs"])
    order = ["ComponentType", "HeaderSchemaVersion", "SchemaVersion"] + [key for key in fields if key not in ("ComponentType", "HeaderSchemaVersion", "SchemaVersion")]
    outputs = {}
    for line_number, line in enumerate(SOURCE.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            raise ValueError(f"Blank example JSONL line {line_number}")
        row = json.loads(line)
        path = (EXAMPLES / row["File"]).resolve()
        if EXAMPLES.resolve() not in path.parents or path.suffix != ".json" or path.name == SOURCE.name or path in outputs:
            raise ValueError(f"Invalid or duplicate example path on line {line_number}")
        compact = row["Instance"]
        name = compact["ComponentType"]
        if name not in type_versions:
            raise ValueError(f"Unknown component type on line {line_number}: {name}")
        instance = {}
        for key in order:
            if key == "HeaderSchemaVersion":
                instance[key] = header["version"]
            elif key == "SchemaVersion":
                instance[key] = type_versions[name]
            elif key in compact:
                instance[key] = compact[key]
            elif key == "ForeignIDs":
                instance[key] = {}
            elif key in required:
                raise ValueError(f"Missing required Instance.{key} on line {line_number}")
            elif "null" in fields[key].get("type", []) or "anyOf" in fields[key]:
                instance[key] = None
            else:
                raise ValueError(f"Cannot infer Instance.{key} on line {line_number}")
        if set(compact) - set(fields):
            raise ValueError(f"Unknown Instance field on line {line_number}")
        result = {"Instance": instance, "Provenance": merge(provenance, row.get("Provenance", {}))}
        if "Payload" in row:
            result["Payload"] = row["Payload"]
        outputs[path] = (json.dumps(result, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    outputs = build()
    extras = set(EXAMPLES.rglob("*.json")) - set(outputs)
    if extras:
        raise SystemExit(f"Unlisted examples: {sorted(str(path) for path in extras)}")
    if args.check:
        stale = [path for path, expected in outputs.items() if not path.is_file() or path.read_bytes() != expected]
        if stale:
            raise SystemExit(f"Stale examples: {len(stale)}. Regenerate and review.")
        print(f"{len(outputs)} full examples are current")
    else:
        for path, data in outputs.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        print(f"Generated {len(outputs)} full examples")


if __name__ == "__main__":
    main()
