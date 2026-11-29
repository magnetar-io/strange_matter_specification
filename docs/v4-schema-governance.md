# Maintaining the V4 component type library

## Source and generated outputs

Edit a component type in its domain directory under `Component_Schema/v4/Component_Types/StrangeMatter/`. Each standalone schema composes the V4 envelope and fixes one complete `Instance.ComponentType` and `Instance.SchemaVersion`. Keep domain directories for reviewable changes and stable links. The publisher-qualified type name, rather than a numeric component ID, identifies the contract.

Run `python scripts/build_component_library.py` after editing a type or the envelope. It generates two deterministic outputs from the same sources:

- `component-type-library.jsonl`: one self-contained schema record per line, with type name, version, source path, and source SHA-256. This is convenient for indexing and distributing a library of definitions.
- `component-type-library.schema.json`: one self-contained JSON Schema with every published type under `$defs/Types` and a top-level `oneOf`. Ordinary JSON Schema validators can use this as one file.

Do not edit either generated output. Run `python scripts/build_component_library.py --check` before committing. CI runs the same check. A generated file changes only when its source schema or the shared envelope changes.

## Type lifecycle

Create a new type schema before emitting its instances. Put the selection-critical contract in `ComponentType` and `ComponentClassification`; values remain in `Payload`. Give new type contracts a `1.0` schema version. Keep existing type names stable. A published type may gain compatible optional data with a version bump; review changes to required fields, payload interpretation, reference semantics, and enum constraints as potential breaking changes. A replacement contract receives a new type name or a versioned migration plan. Preserve older schemas needed to read stored instances. Mark a retired type `deprecated: true`, move it into `Deprecated/`, and document the replacement; do not silently reuse its name for a different contract.

The generic `StrangeMatter.Collection.View.Membership` schema remains in `Deprecated/` for historical V4 data. New producers use the explicit `View.2D.Membership` or `View.3D.Membership` type and matching display settings. Existing generic view instances need a reviewed migration that chooses their output dimension; a classifier string alone is not always enough evidence.

## Review and publication

For every schema change, check that the title, filename, `Instance.ComponentType` const, and `Instance.SchemaVersion` const agree; that all local references resolve; that the generated outputs are current; and that a real instance validates against the type schema. Review payload and reference compatibility against already published data. The repository publishes Strange Matter-owned types; another publisher owns and versions its own namespace. Downstream repositories may pin exact schema revisions and update them as a reviewed change.

This workflow borrows the source-schema/module distinction and compatibility discipline described in [Motif's contributing guide](https://github.com/motif-io/motif-proto/blob/main/CONTRIBUTING.md). Motif uses Protobuf packages, globally allocated numeric component IDs, and Buf breaking checks; Strange Matter uses publisher-qualified strings and JSON Schema, so those mechanisms are not copied literally.
