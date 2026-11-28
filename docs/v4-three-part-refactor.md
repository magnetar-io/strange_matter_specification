# Strange Matter V4: three-part component draft

This is the standalone draft on `codex/v4-schema`. The [V4 draft schema](../Component_Schema/v4/Header_Schema/component_v4.draft.schema.json) separates information by retrieval need while keeping the identifying header available without reading a payload.

## The three pieces

| Piece | Purpose | Returned by a compact component call? |
| --- | --- | --- |
| `Instance` | Identity, type, K classification, state, format, and structural relationships. It contains enough to find and select a component. | Yes |
| `Provenance` | Initiating human or agent, producing tool, and project or source-document context for this component. A collection type may explicitly share selected context facts with members. | Separately, on request |
| `Payload` | The value or URI defined by the component type and producing app. | On request, independently of provenance |

`Instance` is required. `Provenance` and `Payload` are independently optional in the envelope, allowing API projections without changing the component's identity. An omitted piece means **not included in this representation**; it must not be interpreted as proof that the piece does not exist. API implementations should make that distinction explicit in their response contract.

## Creating an entity

The first component published for every new entity is `StrangeMatter.Entity.Identity`. Give it a new `EntityGUID` and ordinary component/version GUIDs. Its payload holds the name, number, display name, aliases, external identifiers, or specialty attributes that start describing the entity. That component is how the entity is created; there is no separate entity record. Later components share its `EntityGUID` but have their own component identities. This applies to a meeting, a view, a door, and the collection entity itself. When an initial attribute becomes an independently useful reusable contract, give it a dedicated component type rather than growing the universal header.

JSON Schema validates each component's shape but cannot establish cross-document creation order. A producer should publish the Identity component first; a repository or API accepting a new `EntityGUID` should require that entity's Identity component before accepting its other components.

## Collection direction and payloads

**The collection points to the components it uses, in its payload. Referenced components never point to their collection.** This is the source direction for a collection component. A referenced component can be created, fetched, and validated without knowing that a collection will later include it. The header identifies the component as a collection and classifies it; membership and relationship values are the collection's data. The [collection-type guide](v4-collection-types.md) distinguishes series, assembly, system, group, deliverable, scene, and hierarchy payload contracts.

A collection is an entity first established by an Identity component. A separate `StrangeMatter.Collection.*` component on that entity has a type-specific payload. The `ComponentType` value names the publisher, reusable contract, and use: `StrangeMatter.Collection.Hierarchy` means a Strange Matter collection used as a hierarchy, just as `IFC.BRep.Instance` means reusable B-rep geometry used as an instance. `IFC.BRep.Typical` marks a B-rep component intended for repeated use; the suffix is forward-looking and does not itself reference an earlier component. Wall, door, or another subject can be stated in K classification while the geometry type remains reusable. The `StrangeMatter.Collection.Series` payload is an array of exact `{ ComponentGUID, ComponentVersionGUID }` pairs. An optional `MemberLabel` on each pair can say `Meeting 2`; the collection entity's Identity payload can say `Team Meetings`. The referenced component carries no collection GUID, collection version, series name, order key, or inherited-provenance pointer. `Relations` with `Kind: "extends"` can link an ordinary component to another source entity; collection membership remains in the collection payload.

For a building program, use `StrangeMatter.Collection.Hierarchy` with a K classification identifying the building program. Each payload entry references a member's exact component version, optionally references its parent entry, and stores a `FractionalIndex` key for ordering siblings. The key describes that member's place **in this hierarchy**, so changing the order publishes a new collection version; it does not modify the member component. A resolver checks parent membership, sibling-key uniqueness, reference existence, and cycles. The producer and consumer must agree on an ordering-key encoding before sorting. A different ordering relationship belongs in the payload of the type that owns it, not in the universal component header. The [building program example](../Component_Schema/v4/examples/building-program-hierarchy.json) places two spaces under an area; each entity has its own Identity component.

Spatial information is likewise optional entity data. Publish a `StrangeMatter.Spatial.Context` component on the entity whose location or containment is being described; its payload stores spatial paths and references. Other components on that entity share the `EntityGUID` and do not repeat spatial context. A consumer can find the spatial component by entity and type when location matters.

## Source relationships and supersession

`Instance.Relations` is one array of typed links. Each entry declares `Scope: "entity"` with an `EntityGUID` target or `Scope: "component"` with an exact `ComponentGUID` and `ComponentVersionGUID` target. Its independent `Kind` declares the action. `Kind: "extends"` currently uses entity scope when a component adds information about another entity. `Kind: "supersedes"` can replace either a whole entity or an exact component version. Further kinds need published meanings; consumers preserve unknown kinds without acting on them. `Instance.InheritsFrom` separately targets an exact component version when the new component reuses values. These meanings are independent: superseding a requested placeholder does not imply copying its payload, and using a typical geometry does not imply superseding it. Components on the same entity already share `EntityGUID`, so a new geometry component needs no self-extension link.

In the [requested wall](../Component_Schema/v4/examples/requested-wall-identity.json) and [realized wall](../Component_Schema/v4/examples/realized-wall-identity.json) examples, the second Identity version keeps the wall's `EntityGUID` and the Identity `ComponentGUID`, gets a new `ComponentVersionGUID`, and points `supersedes` to the exact requested version. A later geometry component would receive its own `ComponentGUID` on that wall entity. The requested version remains an immutable historical record; consumers can derive that it is no longer current from the new version's relation. A deliberate replacement component may have a different `ComponentGUID` while still targeting the prior version.

The [replacement wall](../Component_Schema/v4/examples/replacement-wall-identity.json) creates a different entity and uses `Scope: "entity", Kind: "supersedes"` to point to the prior wall entity. That relation says the replacement takes the place of the whole earlier entity; it does not claim the two entities share component identities or payload values. Entity and component supersession can therefore use the same kind without confusing their targets.

An `InheritsFrom` target must have a payload contract declared compatible with the inheriting type. The reference declares the source's complete `ComponentType`, and each inheriting type schema constrains it to an explicit set of allowed source names. Most current Strange Matter type schemas allow only their own exact type. An `IFC.BRep.Instance` schema could allow `IFC.BRep.Instance` and `IFC.BRep.Typical`; a corresponding typical schema could allow the same pair. A shared prefix alone does not authorize inheritance across distinct contracts. A resolver must fetch the target version, check its `ComponentGUID` and `ComponentVersionGUID`, verify its actual `ComponentType` is allowed, and reject self-reference or cycles. JSON Schema cannot compare fields across documents. Each type schema must define what inheritance means for its payload before a producer relies on it. Geometry reuse and placement built on a prior placement are motivating cases; this draft does not yet define their merge or transform rules.

For either illustrative IFC B-rep type, the type schema can constrain the source declaration with `"InheritsFrom": { "properties": { "ComponentType": { "enum": ["IFC.BRep.Instance", "IFC.BRep.Typical"] } } }` under `Instance.properties`. The full component type on the new component still has its own `const`. This permits references among B-rep components without saying that every typical must inherit from anything or that every instance must point to a typical.

To find collections using a component version, a resolver can index each type's payload references as collections are stored or loaded; a query need not reopen every payload. For Series, match both `ComponentGUID` and `ComponentVersionGUID`. A collection's new version can change its payload or provenance without changing a referenced component. A collection's provenance always describes its own component. Only a type that explicitly declares shared context may contribute selected facts to a member's provenance response; return them with collection attribution. Multiple collections may make claims about one component, so the API must not silently merge conflicts.

For Series, the in-memory member array may start empty and be populated by a loader. In a serialized API response, an omitted `Payload` means membership was not requested or returned; `Payload: []` means it was returned and the series currently covers no component versions. A loader needs persisted collection data or an index to populate the array; an empty array alone cannot discover members.

Validate a full stored collection against its type schema. Collection.Series requires the payload array; future collection types may require objects, trees, or graphs instead. Validate an API projection that deliberately omits the payload against the common envelope and the selected `Instance` constraints; it is not a complete stored collection document.

The references establish which versions are covered. UUIDs alone do not authenticate bytes or prove that a publisher is trusted; integrity and access control remain transport or future protocol concerns. JSON Schema validates the reference shapes but cannot prove that a listed component exists or that the collection's claims are true.

For the recording example, first create [Team Meetings Identity](../Component_Schema/v4/examples/series-identity.json), then its [collection component](../Component_Schema/v4/examples/series-collection-with-provenance.json). Separately create [Meeting 2 Identity](../Component_Schema/v4/examples/meeting-identity.json); its [recording](../Component_Schema/v4/examples/meeting-session-compact.json) and [transcript](../Component_Schema/v4/examples/meeting-transcript-compact.json) components share the meeting `EntityGUID` but contain no collection reference. The collection payload lists the meeting Identity, recording, and transcript versions. Meeting 3 would get another Identity component and entity GUID; a later collection version could cover its components too.

## Field placement

| Information | V4 draft placement | Reason |
| --- | --- | --- |
| `ComponentType`, `SchemaVersion`, `KomponentClassfication`, `Status`, `EntityGUID`, `ComponentGUID`, `ComponentVersionGUID`, `PayloadDataType` | `Instance` (required) | Select and identify without fetching other pieces; the type carries the collection or other role. |
| `Relations`, `InheritsFrom` | `Instance` (as applicable) | Scoped entity or component relations, including extension and supersession, separate from compatible-type value inheritance. |
| Collection membership and relationships | Collection `Payload`, shaped by its type schema | Series uses an array of exact component-version references; other collection types may use graphs or objects. |
| `Date`, component-specific `ForeignIDs`, `Assignment` | `Instance` (optional) | Preserve header-first lookup for a component's time, external representation, or assignment. |
| Spatial containment paths | `StrangeMatter.Spatial.Context` `Payload` | Spatial context describes the entity through one dedicated component. |
| Hierarchy parent and sibling `FractionalIndex` | `StrangeMatter.Collection.Hierarchy` `Payload.Entries[]` | Order and hierarchy are facts about a collection relationship, not the member's universal header. |
| Name, number, display name, aliases, entity-level external IDs, initial specialty attributes | First `StrangeMatter.Entity.Identity` component's `Payload` | These describe the entity, not every component header. |
| Series name and member label | Collection entity's Identity `Payload.Name` plus optional Collection.Series `Payload[].MemberLabel` | Series identity and member values belong to components that declare them. |
| Detailed assignment and other mature domain values | Dedicated component payloads when needed | They can be independently useful beyond a header lookup. |
| A source file, page, or position for an entity or exact component version | `StrangeMatter.Source.Locator` `Payload` | The locator itself is an independent component that explicitly targets the entity or component version it locates. |
| `Initiator` (`HumanID` or `AgentID`) and producing `Source` (`ToolID`, optional version/run ID) | Direct `Provenance` | These identify who caused this component to be created and which tool produced it. IDs are opaque; their issuance is outside the schema. |
| Project and source-document `Context` | `Provenance` (direct or collection-supplied when type-declared) | Selected context facts can be retrieved separately and shared across covered components. |
| `Payload` | `Payload` | Its contract remains with the type publisher or app. |

Put a location in a separate `StrangeMatter.Source.Locator` component sharing the target entity's `EntityGUID`. The payload must choose `Scope: "entity"` and explicitly target the `EntityGUID`, or choose `Scope: "component"` and target an exact `ComponentGUID` and `ComponentVersionGUID`. For the latter, a resolver confirms that the target belongs to the locator's entity. The [building-program locator](../Component_Schema/v4/examples/building-program-locator.json) points to a whole program; the [program-space locator](../Component_Schema/v4/examples/program-space-locator.json) points to one extracted component version. `Provenance.Context.Path` or `.Document` can still describe an input source in the component's history; the Locator identifies where its target is found.

A component can carry direct `Provenance`. `Initiator.Kind` is `human` or `agent`, with the corresponding `HumanID` or `AgentID`; `Source.Kind` is `tool`, with `ToolID`. An optional `Authority` can scope an otherwise local ID, while `Version` and `RunID` distinguish a tool release and one execution. The schema does not specify where IDs come from. A collection can carry shared project or source context when its type declares how those facts apply to members; its initiator and tool remain the collection's own. Entity-level external IDs can live in an Identity payload; component-specific external IDs remain available in `Instance.ForeignIDs`.

The [transcript provenance example](../Component_Schema/v4/examples/meeting-transcript-with-provenance.json) shows an agent initiating a transcript produced by a tool. The compact transcript example represents the same component version without returning its provenance.

The draft permits a component's direct `Provenance` and one or more covering collections' `Provenance` together. They are separately attributed sources, not an implicit deep merge. A producer and consumer need a defined conflict rule before treating them as one flattened provenance record.

## Agent narration (proposed)

An agent may need a richer explanation of how to interpret one component or a set of components. That narration is content with its own author, version, and lifecycle, so it should be a dedicated component rather than an optional field repeated across sparse `Instance` headers. It follows the same identity-first rule as other components; a narration spanning unrelated entities can have its own entity. Its payload would contain the narrative and explicit targets: one exact component version or an array of exact component versions. The narration component points to those targets; targets have no backlink. A future narration type schema should define whether an entity-wide target is also useful and how narration behaves when a target is superseded. This does not replace the human-facing name or description in an Identity or information component.

A service can index narration targets and optionally include matching narration in a component response for agents. That is an API projection of separately stored components, not a new universal header field. One narration can therefore cover many components without adding empty fields to the rest.

## API projections (illustrative)

The schema defines JSON shapes, not routes. A compact component response can return `Instance` and `Payload` while omitting `Provenance`. A separate provenance response can return direct `Provenance` and any type-declared shared context from collections found through an index. A collection response can return its `Instance` alone or include its type-specific `Payload` and `Provenance` independently. A client can select by `Instance.ComponentType`, `Instance.KomponentClassfication`, and `Instance.PayloadDataType` before requesting either provenance or payload content.

## Questions for the next revision

- Define whether a component without direct provenance or coverage from a collection is valid in production. The draft permits it.
- Define the conflict and override policy when direct provenance or multiple collections assert the same field.
- Decide whether collection coverage claims need a digest or signature when components cross trust boundaries.
- Decide whether `Payload` presence must be explicit in API responses so omission cannot be confused with a stored JSON `null`.
- Finalize the inheritance semantics for geometry, placement, and other type-specific payloads before treating `InheritsFrom` as executable composition.
- Decide how to represent a multi-tool generation pipeline. `Provenance.Source` currently identifies one producing tool and may include one `RunID`; it does not describe every prior tool invocation.
- Define how a resolver handles two successor versions that both `supersedes` the same prior version. The schema permits branching; consumers must not silently select one as current.
