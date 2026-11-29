"""Build V4 standalone schemas and the validator bundle from compact JSONL types."""

import argparse
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "Component_Schema" / "v4"
TYPES = BASE / "Component_Types" / "StrangeMatter"
SOURCE = TYPES / "component-type-library.jsonl"
BUNDLE = TYPES / "component-type-library.schema.json"
ENVELOPE = BASE / "Header_Schema" / "component_v4.schema.json"
ENVELOPE_REF = "../../../Header_Schema/component_v4.schema.json"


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
                        target = target[segment.replace("~1", "/").replace("~0", "~")]
                else:
                    visit(item)
    visit(document)


def load_records(header_version, synchronize):
    records = []
    names = set()
    paths = set()
    changed = False
    for line_number, line in enumerate(SOURCE.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            raise ValueError(f"Blank JSONL line {line_number}")
        record = json.loads(line)
        if record.get("HeaderSchemaVersion") != header_version:
            if not synchronize:
                raise ValueError(f"HeaderSchemaVersion mismatch on line {line_number}: expected {header_version}")
            record["HeaderSchemaVersion"] = header_version
            changed = True
        name = record["ComponentType"]
        path = (TYPES / record["SchemaPath"]).resolve()
        if path != (TYPES / record["SchemaPath"]).absolute() or not path.is_relative_to(TYPES.resolve()):
            raise ValueError(f"Unsafe SchemaPath on line {line_number}")
        if path.name != name + ".schema.json" or path == BUNDLE.resolve():
            raise ValueError(f"SchemaPath/name mismatch on line {line_number}")
        if name in names or path in paths:
            raise ValueError(f"Duplicate component type or path on line {line_number}")
        header = record["Header"]
        props = header["properties"]
        if props.get("ComponentType", {}).get("const") != name:
            raise ValueError(f"ComponentType const mismatch on line {line_number}")
        if props.get("SchemaVersion", {}).get("const") != record["SchemaVersion"]:
            raise ValueError(f"SchemaVersion const mismatch on line {line_number}")
        names.add(name)
        paths.add(path)
        records.append((record, path))
    if not records:
        raise ValueError("No component types in JSONL library")
    if changed:
        SOURCE.write_text("\n".join(json.dumps(record, ensure_ascii=False, separators=(",", ":")) for record, _ in records) + "\n", encoding="utf-8")
    return records


def expand_type(record):
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": record["ComponentType"],
        "version": record["SchemaVersion"],
        "HeaderSchemaVersion": record["HeaderSchemaVersion"],
        "description": record["Description"],
        "allOf": [{"$ref": ENVELOPE_REF}] + record.get("AdditionalConstraints", []),
        "type": "object",
    }
    if "Required" in record:
        schema["required"] = record["Required"]
    type_header = copy.deepcopy(record["Header"])
    type_header.setdefault("properties", {})["HeaderSchemaVersion"] = {"const": record["HeaderSchemaVersion"]}
    schema["properties"] = {"Instance": type_header}
    for source, target in (("Provenance", "Provenance"), ("Payload", "Payload")):
        if source in record:
            schema["properties"][target] = record[source]
    if "Definitions" in record:
        schema["$defs"] = record["Definitions"]
    if record.get("Deprecated"):
        schema["deprecated"] = True
    return schema


def build(synchronize=False):
    outputs = {}
    definitions = {}
    header = json.loads(ENVELOPE.read_text(encoding="utf-8"))
    records = load_records(header["version"], synchronize)
    envelope = rewrite_refs(header, "#/$defs/Envelope", ENVELOPE)
    for record, path in records:
        schema = expand_type(record)
        outputs[path] = (json.dumps(schema, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        definitions[record["ComponentType"]] = rewrite_refs(schema, "#/$defs/Types/" + record["ComponentType"], path)
    library = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "Strange Matter V4 component type library",
        "HeaderSchemaVersion": header["version"],
        "description": "Generated self-contained validator union of published and deprecated Strange Matter V4 component types. Edit component-type-library.jsonl and regenerate.",
        "oneOf": [{"$ref": "#/$defs/Types/" + name} for name in sorted(definitions)],
        "$defs": {"Envelope": envelope, "Types": definitions},
        "x-sourceSchemas": [record["SchemaPath"] for record, _ in records],
    }
    check_local_refs(library)
    outputs[BUNDLE] = (json.dumps(library, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if any generated schema differs from the JSONL source")
    args = parser.parse_args()
    outputs = build(synchronize=not args.check)
    actual = set(TYPES.rglob("*.schema.json"))
    if args.check:
        stale = [path for path, expected in outputs.items() if not path.is_file() or path.read_bytes() != expected]
        extras = actual - set(outputs)
        if stale or extras:
            raise SystemExit(f"Generated schemas are stale or unlisted: {len(stale)} stale, {len(extras)} unlisted. Run the build and review extra files.")
        print(f"{len(outputs) - 1} standalone schemas and the bundle are current")
    else:
        extras = actual - set(outputs)
        if extras:
            raise SystemExit(f"Unlisted schema files must be reviewed: {sorted(str(path) for path in extras)}")
        for path, data in outputs.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        print(f"Generated {len(outputs) - 1} standalone schemas and {BUNDLE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
