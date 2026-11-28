# Strange Matter V4

Strange Matter represents a subject as an **entity** described by independently authored **components**. A component's type and component classification identify what it contains before a consumer opens its payload.

This branch contains Strange Matter V4. The authoritative contract is the [three-part component envelope](Component_Schema/v4/Header_Schema/component_v4.schema.json). Agents creating components or type schemas should follow the [Strange Matter V4 skill](.agents/skills/strange-matter-v4/SKILL.md). The [design note](docs/v4-three-part-refactor.md) explains retrieval and collection coverage.

The directories serve different roles: `Header_Schema/` defines fields shared by every component, `Component_Types/StrangeMatter/` defines reusable type constraints against that envelope, and `examples/` contains standalone component instances. Examples repeat the universal header shape so each JSON file can be read and validated on its own; they are not additional schema definitions. Distinct components on one entity share `EntityGUID`, while distinct versions of one component share `ComponentGUID`.

The classification change is recorded as envelope version `4.1`. Existing Strange Matter type schemas and examples use schema version `1.1`; the new Entity.Classification type starts at `1.0`. Producers using the former `KomponentClassfication` object must emit the new string field and publish a separate entity classification component when the entity kind matters.

For mappings from JSON data or JSON Schema, use the [JSON to Strange Matter V4 skill](.agents/skills/json-to-strange-matter-v4/SKILL.md) to review component boundaries and preserve source constraints.

## Three parts

| Part | Purpose |
| --- | --- |
| `Instance` | Required identity, type, `ComponentClassification`, status, format, and component-specific facts needed to select the component. |
| `Provenance` | Optional human/agent initiator, source kind and optional tool ID, source URI/document/data source, and project context, retrievable separately or partly supplied by a covering collection. |
| `Payload` | Optional app- or type-owned data, inline JSON, a URI, or encoded content according to the type contract. |

All repository examples show this full envelope and the same universal fields. They use `null` for optional values without example data, while each component type retains its own payload shape.

The [component type library](Component_Schema/v4/Component_Types/StrangeMatter/README.md) contains reusable Strange Matter type schemas. Define a type schema when a workflow needs it, then create instances that validate against that schema. `ComponentType` names the reusable contract; the single-string `Instance.ComponentClassification` names this component's specific use or representation; `Instance.PayloadDataType` identifies its format. An [Entity.Classification component](Component_Schema/v4/Component_Types/StrangeMatter/Identity/StrangeMatter.Entity.Classification.schema.json) separately classifies the entity, so its kind need not be repeated in every component header. See the [door classification example](Component_Schema/v4/examples/door-classification.json).

An optional [Agent.Description component](Component_Schema/v4/Component_Types/StrangeMatter/Agents/StrangeMatter.Agent.Description.schema.json) carries agent-facing Markdown guidance. Its `extends` relation explicitly targets an entity or exact component version; a sender can share that component independently of the subject.

**Create every new entity by publishing an [Entity.Identity component](Component_Schema/v4/Component_Types/StrangeMatter/Identity/StrangeMatter.Entity.Identity.schema.json) first.** It has the same universal `Instance` header as other components. Its payload holds the entity's human-facing name, number, aliases, external IDs, and initial specialty attributes. Later components reuse its `EntityGUID` instead of repeating those values in their headers. Collection entities follow the same rule.

## Collections and sources

A collection entity starts with an Identity component. A `StrangeMatter.Collection.*` component on the same entity defines the collection contract; there is no separate `UsedAsA` field. `StrangeMatter.Collection.Series` stores exact member-version references in a payload array. `StrangeMatter.Collection.Hierarchy` stores parent-child entries and `FractionalIndex` sibling order keys in its payload; a building program is one classified use. **The reference goes from collection to covered component. A covered component carries no collection-membership back-pointer.** A child entity may separately point to a structural parent with `sub_entity_of`, even when that parent also owns a collection; this does not enroll the child in a collection version. A service can index member references when storing a collection, so reverse lookups need not reopen every payload. For a series, an omitted payload was not returned; `Payload: []` is a loaded, empty collection. The [collection-type design guide](docs/v4-collection-types.md) explains the boundaries.

The [building program example](Component_Schema/v4/examples/building-program-hierarchy.json) shows a hierarchy with two ordered spaces under a work area. Its members carry no fractional index or parent pointer.

Spatial context is an optional [Spatial.Context component](Component_Schema/v4/Component_Types/StrangeMatter/Spatial/StrangeMatter.Spatial.Context.schema.json) on the entity it describes. Its `Instance.Relations` carries entity links, with path and depth in each relation's `Qualifier`; the other components on that entity do not repeat them.

Source resource identity stays in `Provenance.Context` as `Path`, `Document.Name`, or `DataSource`. A separate [Document.Source component](Component_Schema/v4/Component_Types/StrangeMatter/Documents/StrangeMatter.Document.Source.schema.json) says where an entity's or component version's information came from. Its `EntityGUID` identifies an entity-wide source; an optional component-scope `extends` relation narrows it to one exact component version. The type supplies the source meaning. Its payload contains only local page, sheet, cell, or position values. The [program source](Component_Schema/v4/examples/building-program-document-source.json) and [program-space source](Component_Schema/v4/examples/program-space-document-source.json) show both cases.

The [series Identity](Component_Schema/v4/examples/series-identity.json) establishes the collection entity. The [meeting Identity](Component_Schema/v4/examples/meeting-identity.json) establishes the meeting entity. The [meeting collection example](Component_Schema/v4/examples/series-collection.json) covers the meeting Identity, [recording session](Component_Schema/v4/examples/meeting-session.json), and [transcript](Component_Schema/v4/examples/meeting-transcript.json). These three covered components share one meeting `EntityGUID`, have separate component identities, and contain no series or collection pointer.

`Instance.InheritsFrom` is a source reference to an exact component version with a **compatible representation contract**. An `IFC.BRep.Instance` type can allow a source of type `IFC.BRep.Typical` or `IFC.BRep.Instance`; the type schema declares allowed source types. `Typical` signals intended reuse and does not itself point to a source. Each entry in the single `Instance.Relations` array declares `Scope` (`entity` or `component`) and `Kind`. `extends` adds information about an entity or exact component version; `supersedes` can replace either; `sub_entity_of` links a full child entity to its structural parent. The [door](Component_Schema/v4/examples/door-identity.json), [panel](Component_Schema/v4/examples/door-panel-identity.json), and [frame](Component_Schema/v4/examples/door-frame-identity.json) show distinct entities linked this way. A resolver verifies referenced targets and rejects inheritance and parentage cycles. The type schema defines how inherited payload values combine. The [realized wall](Component_Schema/v4/examples/realized-wall-identity.json) supersedes a component version; the [replacement wall](Component_Schema/v4/examples/replacement-wall-identity.json) supersedes an entity.

The API's provenance conflict policy, integrity model, and precise representation of omitted versus stored-null payloads remain open design decisions in the [design note](docs/v4-three-part-refactor.md).
