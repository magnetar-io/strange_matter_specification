---
name: csharp-to-strange-matter-v4
description: Map C# object models and their JSON Schemas into Strange Matter V4 entity and component contracts. Use for BHoM-like migrations, reviewed ECS decomposition, adapters, and schema-backed examples.
---

# Map C# models to Strange Matter V4

Read the [V4 component skill](../strange-matter-v4/SKILL.md), [component envelope](../../../Component_Schema/v4/Header_Schema/component_v4.draft.schema.json), and applicable type schemas before creating output. Treat a C# class or JSON Schema as source material, not as an automatic entity or component boundary.

## Review the boundary

Inventory the source classes, properties, constraints, identifiers, and exchange workflow. Group data into components by independent authorship, versioning, reuse, and consumption. Keep coupled fields together when splitting them would lose meaning or validation, such as the two endpoints that jointly define connectivity. A subject may have many components, and a source class does not necessarily become one entity. Create the entity's Identity component first, then give each contribution its own component and version GUIDs on the same entity GUID.

Name a component type for the reusable representation and use, not the host class. Use K classification to identify the particular subject or interpretation without reading the payload. Define an actual V4 type schema before producing instances. Distinguish a component whose payload **is a schema definition** from a component whose payload contains **runtime values**; the former does not establish the latter's contract automatically.

## Preserve semantics across the split

Audit requiredness, nullability, allowed alternatives, units, coordinate frames, defaults, and cross-field rules. Retain each source rule in the selected component schemas or specify a cross-component validator; stop a projection when a rule would otherwise be lost. Keep source schemas at a pinned revision, record source identifiers as foreign IDs or provenance, and describe any derived projection as a projection rather than an unchanged source document. Preserve source license and attribution when distributing source material.

C# namespaces, class inheritance, object properties, and JSON Schema `$ref` describe the source model; they do not create Strange Matter relationships by themselves. Define actual entity links and component reuse explicitly: `Extends` augments an entity, `InheritsFrom` references a pinned compatible component version, and a collection payload names the components it covers. Specify target identity, roles, cardinality, version selection, and missing-target behavior for any domain relationship. A Typical type suffix signals intended reuse but creates no link on its own.

## Produce and check the adapter

Keep source integration metadata distinct from domain values. Map stable source identities to entity GUIDs, preserve component GUIDs across versions, and issue a new component-version GUID when one contribution changes. Reassemble a C# object at the adapter boundary only when a consumer needs it. Validate full documents against the V4 envelope and their type schemas; test representative nullable values, polymorphic alternatives, cross-component rules, identity stability, and missing or conflicting contributions. Document any source fields or relationships the adapter cannot yet round-trip.
