<p align="center">
  <img src="Logo.png" alt="Strange Matter logo" width="280" />
</p>

# Strange Matter Protocol

**It's What Data Craves.**

Design information rarely begins or ends in one model. A requirement may start in a PDF, a proposed space in a spreadsheet, and its eventual geometry in a modeling tool. Firms and software systems may each describe part of the same work in their own terms. Strange Matter provides a common layer of identity, type, version, provenance, and relationships so these pieces can be found and connected while retaining their original data and standards. A door, room, view, meeting, or collection can have independently authored components from different people and systems; each component identifies what it represents before a consumer reads its payload.

The connections themselves need not assume one universal model of every domain. Publishers can choose component boundaries that fit their data and still exchange exact, versioned references. Repeated uses should become shared type contracts and documented relationship meanings so consumers do not have to reinterpret every exchange. Different modeling choices can coexist as those conventions develop. The [building program, requirements, and meetings example](Component_Schema/v4/examples/demonstrations/building-program-requirements-meetings/README.md) starts with documents, spaces, and a meeting action before there is a 3D building model. Its program spaces and specification items connect source requirements with a meeting-generated requirement; later geometric and application-specific components could connect to those same spaces and requirements without replacing the earlier records.

## Why the data is explicit

Other systems also expose detailed design data as components. The [Autodesk AEC Data Model](https://aps.autodesk.com/en/docs/aecdatamodel/v1/developers_guide/overview/) makes granular model data available through its cloud API. [Motif](https://github.com/motif-io/motif-proto/blob/main/README.md) publishes versioned Protobuf component contracts for its platform. These are useful ways to work with structured data. Strange Matter puts the exchange contract in the component records themselves: each record identifies its type and version, the entity it describes, and its relationships; provenance and payload can be included or retrieved separately.

That makes the format deliberately verbose. IDs, versions, and context may recur across records, while collections explicitly list the component versions they cover. The extra structure lets different owners publish, move, and combine their own pieces of an entity while preserving what each piece means and where it came from. A platform can still index the data, enforce permissions, and offer convenient APIs. The component records and their referenced context are designed to remain usable when they move between platforms, without requiring one platform to remain the authority for every relationship.

The header also separates **finding and understanding data** from **retrieving the data itself**. Its typed `Instance` fields say what a component is, how it is classified, which schema version governs it, what format its payload uses, and how it relates to other records. A client can make a small discovery request for headers, choose the component versions it needs, and then fetch only those payloads. This matters when payloads are large or remote, and it lets an API offer useful search and selection without requiring clients to download and inspect every payload first.

Producers may [capture first and derive later](docs/v4-component-model.md#capture-first-derive-later): get source data and the metadata needed to interpret it into independently versioned components, then let other systems produce open formats, analyses, or other products as new components. This can keep extraction from a source application fast and thorough while allowing conversion work to happen later without repeatedly reopening the source.

## Current specification

This repository defines **Strange Matter V4**. The authoritative [component envelope schema](Component_Schema/v4/Header_Schema/component_v4.schema.json) has version `4.4`. The [Strange Matter component type library](Component_Schema/v4/Component_Types/StrangeMatter/README.md) contains the types published here; other publishers can define their own types against the same envelope. The [component model](docs/v4-component-model.md) explains field placement and relationships, and the [collection guide](docs/v4-collection-types.md) explains collection contracts.

| Where to start | Use it for |
| --- | --- |
| [V4 envelope schema](Component_Schema/v4/Header_Schema/component_v4.schema.json) | Exact shared field names, requiredness, and validation rules. |
| [Component type library](Component_Schema/v4/Component_Types/StrangeMatter/README.md) | Type-specific schemas and the categories available today. |
| [Compact JSONL type library](Component_Schema/v4/Component_Types/StrangeMatter/component-type-library.jsonl) | Editable type-specific header and payload contracts, one per line. |
| [Combined schema library](Component_Schema/v4/Component_Types/StrangeMatter/component-type-library.schema.json) | Generated self-contained validator for all published types. |
| [Example components](Component_Schema/v4/examples/) | Complete JSON instances, including explicit optional header and provenance fields. |
| [Strange Matter V4 agent skill](.agents/skills/strange-matter-v4/SKILL.md) | Guidance for designing, producing, and consuming components. |
| [JSON-to-Strange-Matter skill](.agents/skills/json-to-strange-matter-v4/SKILL.md) | Reviewing a JSON source and mapping it into entities and components. |

## The component model

An entity starts with a [`StrangeMatter.Entity.Identity` component](Component_Schema/v4/Component_Types/StrangeMatter/Identity/StrangeMatter.Entity.Identity.schema.json). Its payload holds the name, number, aliases, external IDs, and other initial human-facing information. The first Identity component establishes a new `EntityGUID`. Later components describing that entity reuse the GUID and have their own `ComponentGUID`; each version has a new `ComponentVersionGUID`. All three are UUIDv7.

Each component uses the same three-part envelope:

| Part | What it contains |
| --- | --- |
| `Instance` | Required component identity, `HeaderSchemaVersion`, type `SchemaVersion`, `ComponentType`, `ComponentClassification`, data `Status`, `PayloadDataType`, and structural references. A consumer can select a component from this header. |
| `Provenance` | Optional initiator, producing source, source resource, and project context. It can be retrieved separately from the component data. |
| `Payload` | Values governed by the component type or producing app. It may be inline JSON, a URI, or encoded content whose meaning the type defines. |

`ComponentType` is a publisher-qualified reusable contract, such as `StrangeMatter.View.GeometricScope` or `StrangeMatter.Collection.Hierarchy.Membership`. `ComponentClassification` is one string describing this component's specific use or representation, such as `floor plan orthographic` or `room boundary geometry`. This lets consumers find the right kind of data without opening `Payload`. A stable subtype may live in `ComponentClassification`: `StrangeMatter.Requirement` with `design requirement` is one example. Publish a separate [`StrangeMatter.Entity.Classification` component](Component_Schema/v4/Component_Types/StrangeMatter/Identity/StrangeMatter.Entity.Classification.schema.json) only when an additional entity-wide taxonomy needs independent authorship or versioning.

Define a type contract before creating a new kind of component. Each compact JSONL record states its `HeaderSchemaVersion`, complete `ComponentType`, and type `SchemaVersion`, plus type-specific header constraints and the payload shape when the publisher owns it. The build checks that the record's header version matches the shared schema, then emits standalone schemas and full examples. When the shared version changes, the build updates the one version value in each JSONL record automatically. See the [view geometric scope type](Component_Schema/v4/Component_Types/StrangeMatter/Views/StrangeMatter.View.GeometricScope.schema.json) and [door classification instance](Component_Schema/v4/examples/door-classification.json). The examples are standalone component records, while the envelope and type schemas define validation rules.

## Relationships and collections

`Instance.Relations` links to an entity or an exact component version. An `extends` relation adds information about its target; `supersedes` identifies an earlier entity or component version replaced by a newer one; `sub_entity_of` identifies a structural child entity. `Instance.InheritsFrom` has a different purpose: it reuses values from a pinned component version whose representation contract is compatible with the new component's type. The type schema declares which source types are allowed. Spatial containment and location use a separate [`StrangeMatter.Spatial.Context` component](Component_Schema/v4/Component_Types/StrangeMatter/Spatial/StrangeMatter.Spatial.Context.schema.json), so sibling components do not repeat those links.

A collection is an entity with its own Identity component and a collection component on the same `EntityGUID`. **The collection payload points to the exact components it uses; those components do not point back to the collection.** [`StrangeMatter.Collection.Series.Membership`](Component_Schema/v4/Component_Types/StrangeMatter/Collections/StrangeMatter.Collection.Series.Membership.schema.json) lists covered component versions. [`StrangeMatter.Collection.Hierarchy.Membership`](Component_Schema/v4/Component_Types/StrangeMatter/Collections/StrangeMatter.Collection.Hierarchy.Membership.schema.json) stores parent-child entries and sibling `FractionalIndex` order keys in its payload. The [combined building program, requirements, and meetings demonstration](Component_Schema/v4/examples/demonstrations/building-program-requirements-meetings/README.md) shows both arrangements.

[`StrangeMatter.Collection.View.2D.Membership`](Component_Schema/v4/Component_Types/StrangeMatter/Collections/StrangeMatter.Collection.View.2D.Membership.schema.json) and [`StrangeMatter.Collection.View.3D.Membership`](Component_Schema/v4/Component_Types/StrangeMatter/Collections/StrangeMatter.Collection.View.3D.Membership.schema.json) group exact displayed component versions into collection-local layers or an unlayered set. Views are the saved presentation grouping; there is no separate Scene collection type. Separate [2D](Component_Schema/v4/Component_Types/StrangeMatter/Views/StrangeMatter.View.2D.DisplaySettings.schema.json) and [3D](Component_Schema/v4/Component_Types/StrangeMatter/Views/StrangeMatter.View.3D.DisplaySettings.schema.json) display settings components govern color, opacity, visibility, and optional 3D camera independently of membership. [`StrangeMatter.Collection.Sheet.Membership`](Component_Schema/v4/Component_Types/StrangeMatter/Collections/StrangeMatter.Collection.Sheet.Membership.schema.json) places views and other components on a page. Each layer has one collection-local `FractionalIndex` key, ordered back to front; multiple members can share it. A sheet's page bounds belong to a separate [`StrangeMatter.Sheet.PageGeometry`](Component_Schema/v4/Component_Types/StrangeMatter/Drawings/StrangeMatter.Sheet.PageGeometry.schema.json) component, while a view's viewing bounds belong to [`StrangeMatter.View.GeometricScope`](Component_Schema/v4/Component_Types/StrangeMatter/Views/StrangeMatter.View.GeometricScope.schema.json).

[`StrangeMatter.Collection.File.Membership`](Component_Schema/v4/Component_Types/StrangeMatter/Collections/StrangeMatter.Collection.File.Membership.schema.json) is a complete manifest of the component versions emitted from one source file under a declared export contract. It lets consumers find or filter a file's exported contents without putting file-membership back-pointers on every component. A linked file's view-specific subset can be a separate collection derived from that manifest.

## Geometry and placement

Author a geometric representation in its local coordinates around `(0, 0, 0)`. Publish a separate [`StrangeMatter.Geometry.Placement`](Component_Schema/v4/Component_Types/StrangeMatter/Geometry/StrangeMatter.Geometry.Placement.schema.json) component that points to the exact representation version through a component-scope `extends` relation. Its row-major 4-by-4 matrix maps local 3D coordinates into a named destination frame; the matrix can represent translation, rotation, scale, reflection, and shear. A 2D curve uses a local `z=0` plane and the same 3D placement contract. Reusable element geometry stays separate from placement, so one representation can be reused at different positions. A view is the exception: its `StrangeMatter.View.GeometricScope` directly records its polygonal footprint and viewing direction in the global 3D frame of the data it views.

Representation and encoding can define distinct component types: [OpenUSD mesh](Component_Schema/v4/Component_Types/StrangeMatter/Geometry/StrangeMatter.Geometry.Mesh.OpenUSD.Typical.schema.json) and [STEP B-rep](Component_Schema/v4/Component_Types/StrangeMatter/Geometry/StrangeMatter.Geometry.BRep.STEP.Typical.schema.json) each have reusable `Typical` and placed `Instance` variants. An instance can pin an exact compatible source through `InheritsFrom`; placement remains separate. The [OpenUSD mesh examples](Component_Schema/v4/examples/openusd-mesh-typical.json) show a reusable binary representation and an inherited instance.

Sheet membership records where a view, annotation, or title block is placed **on the page**. That sheet occurrence is a layout relationship, independent of the view's global 3D scope.

## Provenance, sources, and work

`Provenance.Initiator` identifies the human or agent who caused a component to be created. `Provenance.Source` identifies a tool, document, data source, or URI; `Provenance.Context` identifies its resource and project. A collection type may declare that selected context facts apply to components it covers; the collection's initiator and source still describe the collection itself. For page, sheet, cell, or position inside a source, use a separate [`StrangeMatter.Document.Source` component](Component_Schema/v4/Component_Types/StrangeMatter/Documents/StrangeMatter.Document.Source.schema.json). Optional [`StrangeMatter.Agent.Description`](Component_Schema/v4/Component_Types/StrangeMatter/Agents/StrangeMatter.Agent.Description.schema.json) components can provide agent-facing narration for an entity or exact component version.

Work to be done on data belongs in a [`StrangeMatter.Instruction` component](Component_Schema/v4/Component_Types/StrangeMatter/Instructions/StrangeMatter.Instruction.schema.json). Its payload contains topics, issues, instructions, a person/agent/company/tool recipient, workflow status, timing, and a result. `Instance.Status` describes the instruction component's **data**; `Payload.Status` tracks the **work**. The [assigned](Component_Schema/v4/examples/wall-creation-instruction-assigned.json) and [completed](Component_Schema/v4/examples/wall-creation-instruction-completed.json) wall instructions show that distinction.

## Payload values

Put JSON values directly under `Payload`; do not turn an object into an escaped JSON string:

```json
"Payload": {
  "type": "FeatureCollection",
  "features": []
}
```

A file-based payload can be a URI string. Any non-text payload can instead be stored as bytes outside the JSON envelope, such as a database BLOB column keyed by `ComponentVersionGUID`; its JSON `Payload` is omitted. `Instance.PayloadDataType` identifies the actual encoding in either storage form. The component type defines how to interpret the value and whether a `null` payload means exact reuse through `InheritsFrom`. Component and entity references belong in `Instance.Relations` or `InheritsFrom`, except for collection membership, which belongs in the collection payload. See [payload storage and reuse](docs/v4-component-model.md#payload-storage-and-reuse).

<p align="center">
  <img src="What_Data_Craves.png" alt="Strange Matter: What Data Craves illustration" width="640" />
</p>
