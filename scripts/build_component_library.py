"""Build the self-contained Strange Matter V4 type library from standalone schemas."""

import argparse
import json
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "Component_Schema" / "v4"
TYPES = BASE / "Component_Types" / "StrangeMatter"
OUTPUT = TYPES / "component-type-library.schema.json"
JSONL_OUTPUT = TYPES / "component-type-library.jsonl"
ENVELOPE = BASE / "Header_Schema" / "component_v4.schema.json"


def rewrite_refs(value, prefix, source):
    if isinstance(value, list):
        return [rewrite_refs(item, prefix, source) for item in value]
    if not isinstance(value, dict):
        return value
    result = {}
    for key, item in value.items():
        if key != "$ref":
            result[key] = rewrite_refs(item, prefix, source)
            continue
        path, marker, fragment = item.partition("#")
        if not path and marker and fragment.startswith("/"):
            result[key] = prefix + fragment
        elif path and (source.parent / path).resolve() == ENVELOPE.resolve():
            if marker and not fragment.startswith("/"):
                raise ValueError(f"Unsupported reference in {source}: {item}")
            result[key] = "#/$defs/Envelope" + fragment
        else:
            raise ValueError(f"Unknown external reference in {source}: {item}")
    return result


def check_local_refs(document):
    def visit(value):
        if isinstance(value, list):
            for item in value:
                visit(item)
        elif isinstance(value, dict):
            for key, item in value.items():
                if key == "$ref":
                    if not item.startswith("#/"):
                        raise ValueError(f"Nonlocal generated reference: {item}")
                    target = document
                    for segment in item[2:].split("/"):
                        segment = segment.replace("~1", "/").replace("~0", "~")
                        target = target[segment]
                else:
                    visit(item)
    visit(document)


def build():
    files = sorted(TYPES.rglob("*.schema.json"))
    files = [path for path in files if path != OUTPUT]
    definitions = {}
    records = []
    envelope = rewrite_refs(json.loads(ENVELOPE.read_text(encoding="utf-8")), "#/$defs/Envelope", ENVELOPE)
    for path in files:
        schema = json.loads(path.read_text(encoding="utf-8"))
        name = schema.get("title")
        if not name or name in definitions or path.name != name + ".schema.json":
            raise ValueError(f"Duplicate or mismatched component type: {path}")
        instance = schema.get("properties", {}).get("Instance", {}).get("properties", {})
        if instance.get("ComponentType", {}).get("const") != name:
            raise ValueError(f"ComponentType mismatch: {path}")
        if instance.get("SchemaVersion", {}).get("const") != schema.get("version"):
            raise ValueError(f"SchemaVersion mismatch: {path}")
        definitions[name] = rewrite_refs(schema, "#/$defs/Types/" + name, path)
        standalone = rewrite_refs(schema, "#", path)
        standalone.setdefault("$defs", {})["Envelope"] = envelope
        check_local_refs(standalone)
        records.append({
            "ComponentType": name,
            "SchemaVersion": schema["version"],
            "SourcePath": str(path.relative_to(ROOT)).replace("\\", "/"),
            "SourceSHA256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "Schema": standalone,
        })
    library = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "Strange Matter V4 component type library",
        "description": "Generated self-contained union of published Strange Matter component type schemas. Validate an instance against this library or address one type under #/$defs/Types. Edit the standalone type schemas and regenerate this file.",
        "oneOf": [{"$ref": "#/$defs/Types/" + name} for name in sorted(definitions)],
        "$defs": {"Envelope": envelope, "Types": definitions},
        "x-sourceSchemas": [str(path.relative_to(ROOT)).replace("\\", "/") for path in files],
    }
    check_local_refs(library)
    bundle = (json.dumps(library, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    jsonl = ("\n".join(json.dumps(record, ensure_ascii=False, separators=(",", ":")) for record in records) + "\n").encode("utf-8")
    return bundle, jsonl


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if the library differs from the source schemas")
    args = parser.parse_args()
    bundle, jsonl = build()
    if args.check:
        if not OUTPUT.is_file() or OUTPUT.read_bytes() != bundle or not JSONL_OUTPUT.is_file() or JSONL_OUTPUT.read_bytes() != jsonl:
            raise SystemExit("Component type library is stale; regenerate it")
        print("Component type library and JSONL are current")
    else:
        OUTPUT.write_bytes(bundle)
        JSONL_OUTPUT.write_bytes(jsonl)
        print(f"Wrote {OUTPUT.relative_to(ROOT)} and {JSONL_OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
