"""Check exact references inside the self-contained V4 demonstrations."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMOS = ROOT / "Component_Schema" / "v4" / "examples" / "demonstrations"


def check_demo(directory):
    documents = {
        path.name: json.loads(path.read_text(encoding="utf-8"))
        for path in directory.glob("*.json")
    }
    versions = {}
    entities = set()
    for filename, document in documents.items():
        instance = document["Instance"]
        key = (instance["ComponentGUID"], instance["ComponentVersionGUID"])
        if key in versions:
            raise ValueError(f"{directory.name}: duplicate version {key}")
        versions[key] = document
        if instance["ComponentType"] == "StrangeMatter.Entity.Identity":
            entities.add(instance["EntityGUID"])

    def resolve(reference, filename):
        key = (reference["ComponentGUID"], reference["ComponentVersionGUID"])
        if key not in versions:
            raise ValueError(f"{directory.name}/{filename}: missing component version {key}")
        return versions[key]

    for filename, document in documents.items():
        instance = document["Instance"]
        if instance["EntityGUID"] not in entities:
            raise ValueError(f"{directory.name}/{filename}: entity has no Identity")
        for relation in instance.get("Relations") or []:
            if relation["Scope"] == "component":
                target = resolve(relation["Target"], filename)
                if relation["Kind"] == "extends" and instance["ComponentType"] in (
                    "StrangeMatter.Document.Source",
                    "StrangeMatter.Room.Specification",
                ) and target["Instance"]["EntityGUID"] != instance["EntityGUID"]:
                    raise ValueError(f"{directory.name}/{filename}: extends another entity's component")
                if relation["Kind"] == "transcribed_from" and target["Instance"]["ComponentType"] != "StrangeMatter.Recording.Video":
                    raise ValueError(f"{directory.name}/{filename}: transcript source is not video")
                if relation["Kind"] == "extracted_from" and target["Instance"]["ComponentType"] != "StrangeMatter.Document.Asset":
                    raise ValueError(f"{directory.name}/{filename}: extraction source is not a document asset")
                if relation["Kind"] == "implements_requirement":
                    if target["Instance"]["ComponentType"] != "StrangeMatter.Requirement.Design":
                        raise ValueError(f"{directory.name}/{filename}: specification target is not a requirement")
                    item_keys = {item["Key"] for item in document["Payload"]["Items"]}
                    if relation["Qualifier"]["ItemKey"] not in item_keys:
                        raise ValueError(f"{directory.name}/{filename}: unknown specification item key")
            elif relation["Target"]["EntityGUID"] not in entities:
                raise ValueError(f"{directory.name}/{filename}: missing target entity")

        inherited = instance.get("InheritsFrom")
        if inherited:
            resolve(inherited, filename)

        component_type = instance["ComponentType"]
        if component_type == "StrangeMatter.Collection.Series.Membership":
            for member in document["Payload"]:
                resolve(member, filename)
        if component_type == "StrangeMatter.Collection.Hierarchy.Membership":
            for entry in document["Payload"]["Entries"]:
                member = resolve(entry["Member"], filename)
                if instance["ComponentClassification"] == "building program hierarchy" and member["Instance"]["ComponentClassification"] != "program department hierarchy":
                    raise ValueError(f"{directory.name}/{filename}: program member is not a department collection")
                if instance["ComponentClassification"] == "program department hierarchy" and member["Instance"]["ComponentType"] != "StrangeMatter.Program.Space":
                    raise ValueError(f"{directory.name}/{filename}: department member is not a program space")
                if entry.get("Parent"):
                    resolve(entry["Parent"], filename)

    return len(documents)


def main():
    count = 0
    for directory in sorted(path for path in DEMOS.iterdir() if path.is_dir()):
        count += check_demo(directory)
    print(f"Validated exact references in {count} demonstration components")


if __name__ == "__main__":
    main()
