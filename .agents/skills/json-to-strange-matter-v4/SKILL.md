---
name: json-to-strange-matter-v4
description: Map JSON data or JSON Schema documents into Strange Matter V4 entities, component types, and instances. Use for reviewed ECS decomposition, adapters, and migration examples.
---

# Map JSON to Strange Matter V4

Read the [V4 component skill](../strange-matter-v4/SKILL.md), [component envelope](../../../Component_Schema/v4/Header_Schema/component_v4.schema.json), and applicable type schemas before producing output. Inspect representative JSON documents and any governing JSON Schema. Their nesting and file boundaries provide source structure, not automatic Strange Matter entity or component boundaries.

## Review the boundary

Identify the subject, stable source identifiers, data that consumers need to discover from the header, and groups of values with independent authorship, versioning, reuse, or consumption. Keep coupled values together when splitting them would lose meaning or validation, such as the two endpoints that jointly define connectivity. One JSON object may yield several components, while several source objects may describe one entity. Create the entity's Identity component first; contributions on that entity share its `EntityGUID` and have their own component and version GUIDs.

Name a component type for its reusable representation and use, not a source file path or one object's name. Use the single-string `Instance.ComponentClassification` to identify this component's specific use or representation without opening its payload. Use `ComponentClassification` for a stable subtype when the component already makes the entity's kind discoverable; use separate `StrangeMatter.Entity.Classification` only for an additional independently authored entity taxonomy. Define a V4 type schema before publishing instances. Distinguish a component whose payload **contains a JSON Schema definition** from one whose payload contains **values governed by that definition**; they are different contracts.

Map source tasks, assignments, issue notes, progress, and returned outcomes to a `StrangeMatter.Instruction` component when they describe work to be performed on the data. Keep the intended person, agent, company, or tool in `Instruction.Payload.AssignedTo`; distinguish that recipient from the component's `Provenance.Initiator` and `Provenance.Source`. Keep `Instance.Status` for the data component's state and use `Instruction.Payload.Status` for work progress. Do not recreate the removed `Instance.Assignment` field.

## Preserve source meaning

Audit requiredness, nullability, alternatives, units, coordinate frames, defaults, and cross-field constraints before splitting a document. Retain each source rule in component schemas or specify a cross-component validator; stop a projection when a rule would otherwise be lost. For schema-as-payload components, keep the original schema at a pinned revision, record source identifiers in provenance or foreign IDs, and describe a derived projection as such. Preserve license and attribution when distributing source material.

JSON nesting and JSON Schema `$ref`, `allOf`, or property definitions do not create entity relationships by themselves. Define actual links explicitly: one `Instance.Relations` array uses `Scope: "entity"` for an `EntityGUID` target or `Scope: "component"` for an exact component-version target. `Kind: "extends"` augments another entity or exact component version; `Kind: "supersedes"` replaces either according to scope. `Kind: "sub_entity_of"` belongs on a child entity's Identity component and targets its structural parent entity. The child remains a full entity with its own identity and components. This relation does not assert collection membership; a collection payload names the exact components it covers. Other kinds need published semantics. `InheritsFrom` reuses a pinned compatible component version. For a domain relationship, specify target identity, roles, cardinality, version selection, and missing-target behavior. A Typical type suffix signals intended reuse but creates no link on its own.

When a source JSON document supplies a file, page, cell, or position for an extracted fact, record the source URI/path, document name, or data-source name in `Provenance.Context` and publish a `StrangeMatter.Document.Source` component when the source relationship needs its own component. Its `Instance.EntityGUID` identifies an entity-wide subject; add a component-scope `Kind: "extends"` relation only when the source context applies to an exact component version. Its own `Provenance.Context` identifies the source; its payload holds only `LocalContext` and/or `PositionReference`. Never repeat entity or component IDs in a non-collection payload. Keep local page, cell, and position values out of the universal `Instance` header and `Provenance.Context`.

## Check the mapping

Map stable source identities to entity GUIDs, preserve component GUIDs across versions, and issue a new component-version GUID when one contribution changes. Keep source integration metadata distinct from domain values. Reassemble the source JSON shape at an adapter boundary only when a consumer needs it. Validate full documents against the V4 envelope and their type schemas; test representative nullable values, alternatives, cross-component rules, identity stability, and missing or conflicting contributions. Document any source fields or relationships the adapter cannot yet round-trip.

The [building program and requirements demonstration](../../../Component_Schema/v4/examples/demonstrations/building-program-requirements-meetings/README.md) shows this mapping from a PDF and a space list: exact source asset versions, page and cell locators, extracted requirements, nested collections, and room-specification items linked to requirement versions. Use it as an example of reference direction and independent component boundaries, not as a fixed payload shape for every source.
