# Maintaining the V4 component type library

## Source and generated outputs

Edit `Component_Schema/v4/Component_Types/StrangeMatter/component-type-library.jsonl`. Each line is one compact type contract: explicit `HeaderSchemaVersion`, `ComponentType`, type `SchemaVersion`, description, generated schema path, type-specific `Header`, `Payload` when defined, optional Provenance constraints, and local definitions. The shared header schema is referenced by the build and is not copied into each source record. The one repeated version value is checked against the shared header; a normal build updates it on a shared version change. The publisher-qualified type name, rather than a numeric component ID, identifies the contract.

Run `python scripts/build_component_library.py` after editing a type or the shared header. It produces the standalone schemas in domain directories and one self-contained `component-type-library.schema.json` validator. Stable standalone paths support existing consumers, while the JSONL is the only editable type source. Run `python scripts/build_component_library.py --check` before committing; CI runs the same check.

Edit `Component_Schema/v4/examples/example-library.jsonl` to change example-specific values. Run `python scripts/build_component_examples.py` to generate the full sample components. The build fills `Instance.HeaderSchemaVersion`, derives type `SchemaVersion` from the type library, and expands universal optional fields and provenance. Sample values such as entity GUIDs, component classifications, relations, and payloads stay in the compact records. Run `python scripts/build_component_examples.py --check` before committing; CI enforces it.

`Instance.HeaderSchemaVersion` selects the shared header contract (currently `4.4`); `Instance.SchemaVersion` selects the named `ComponentType` contract. Changing the shared header version requires running the type build, which updates each JSONL record's `HeaderSchemaVersion` and regenerates schemas, followed by the example build. No manual per-type editing is needed. The prior `4.3` header is retained as `Header_Schema/component_v4.3.schema.json` for historical V4 instances.

## Type lifecycle

Create a new type schema before emitting its instances. Put the selection-critical contract in `ComponentType` and `ComponentClassification`; values remain in `Payload`. Give new type contracts a `1.0` schema version. Keep existing type names stable. A published type may gain compatible optional data with a version bump; review changes to required fields, payload interpretation, reference semantics, and enum constraints as potential breaking changes. A replacement contract receives a new type name or a versioned migration plan. Preserve older schemas needed to read stored instances. Mark a retired type `deprecated: true`, move it into `Deprecated/`, and document the replacement; do not silently reuse its name for a different contract.

The generic `StrangeMatter.Collection.View.Membership` schema remains in `Deprecated/` for historical V4 data. New producers use the explicit `View.2D.Membership` or `View.3D.Membership` type and matching display settings. Existing generic view instances need a reviewed migration that chooses their output dimension; a classifier string alone is not always enough evidence.

## Review and publication

For every schema change, check that the type name, generated filename, `Instance.ComponentType` const, and type `Instance.SchemaVersion` const agree; that all local references resolve; that the generated outputs are current; and that a real instance validates against the type schema. Review payload and reference compatibility against already published data. The repository publishes Strange Matter-owned types; another publisher owns and versions its own namespace. Downstream repositories may pin exact schema revisions and update them as a reviewed change.

This workflow borrows the source-schema/module distinction and compatibility discipline described in [Motif's contributing guide](https://github.com/motif-io/motif-proto/blob/main/CONTRIBUTING.md). Motif uses Protobuf packages, globally allocated numeric component IDs, and Buf breaking checks; Strange Matter uses publisher-qualified strings and JSON Schema, so those mechanisms are not copied literally.
