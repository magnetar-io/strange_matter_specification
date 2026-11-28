# V4 collection type boundaries

The publisher-qualified `ComponentType` names a reusable component contract and its use. `StrangeMatter.Collection.Hierarchy` describes a Strange Matter collection used as a hierarchy, in the same way that `IFC.BRep.Instance` describes reusable B-rep geometry used as an instance. A type schema requires the complete string. A component classification identifies the collection component's specific application, such as a building program hierarchy, without changing the collection type. A separate Entity.Classification component identifies the collection entity's kind. The use name describes the component itself; it does not point to another component.

## Every collection is an entity

Create the collection entity's `StrangeMatter.Entity.Identity` component first. Its payload holds the name, number, aliases, and initial human-facing description. Then publish a `StrangeMatter.Collection.*` component on the **same `EntityGUID`**. The collection component's payload expresses its members and type-specific relationships. Additional components on that entity can describe placement, requirements, geometry, status, or other independently useful information.

For example, a door can be an assembly entity. Its Identity component establishes the door and carries the user's door name or number. A panel and frame may each be full entities with their own Identity components and independent geometry or requirements. Each child Identity can declare `Relations: [{ "Scope": "entity", "Kind": "sub_entity_of", "Target": { "EntityGUID": "<door GUID>" } }]`. A future `StrangeMatter.Collection.Assembly` component on the door entity could select exact component versions and record their assembly roles or configuration. A placement component on the door entity can say where the door is placed. The assembly payload should not become a catch-all for placement or every other fact about the door.

Collection payloads point to the components they use; referenced components carry no collection-membership back-pointer. A `Relations` entry chooses `Scope: "entity"` or `Scope: "component"`; `extends` adds information to another entity or exact component version, `supersedes` can replace either, and `sub_entity_of` makes the source entity a structural child of another entity. `InheritsFrom` reuses an explicitly allowed compatible component type. Neither field is a collection member list. A child-to-parent relation can target an entity that also owns a collection component, but it does not assert membership in any particular collection version. A collection's header identifies its kind, classification, identity, and payload format without opening the payload. The membership and relationship values belong in its payload. Services may index those references at ingestion for fast reverse lookup.

## Type families

[Collection.Series](../Component_Schema/v4/Component_Types/StrangeMatter/Collections/StrangeMatter.Collection.Series.schema.json) and [Collection.Hierarchy](../Component_Schema/v4/Component_Types/StrangeMatter/Collections/StrangeMatter.Collection.Hierarchy.schema.json) have published V4 type schemas. The other names below are design candidates; define their payloads with a real producer before creating schemas.

| Candidate `ComponentType` | Distinct payload contract to define |
| --- | --- |
| `StrangeMatter.Collection.Series` | Ordered or labeled entries in a named sequence; the current schema is an array of exact component-version references with optional member labels. |
| `StrangeMatter.Collection.Assembly` | Parts and their roles in an assembled thing. The assembly's placement and other properties can be separate components. |
| `StrangeMatter.Collection.System` | Connected elements, connection meaning, and any meaningful flow or calculation order. An ordered list alone may not express the topology. |
| `StrangeMatter.Collection.Group` | Members plus an assertion or trait that the group makes about them. If no assertion exists, assess whether another collection type already covers the use. |
| `StrangeMatter.Collection.Deliverable` | A named, intentionally selected set of component versions with deliverable or publication semantics. |
| `StrangeMatter.Collection.Scene` | Members plus scene or presentation traits used to bring them together. |
| `StrangeMatter.Collection.Hierarchy` | Parent-child entries with exact member-version references and `FractionalIndex` sibling order keys. A building program is one classified use. Relative placement, if needed, belongs in a spatial or placement component. |

These contracts may use arrays, objects, trees, or graphs. Do not force them into the Series array shape merely because they are collections. If two proposed types turn out to have the same payload contract and semantics, use one type with different component classifications. A hierarchy's order key belongs to its payload entry, because it expresses the position of a member within that particular hierarchy; referenced members have no order field or back-pointer.

## Provenance scope

A collection component's `Provenance` always describes that **collection component**. Its type may also declare that selected source-resource or project context facts are shared with listed components; coverage alone does not make every provenance field inheritable. In particular, the collection's `Initiator` and `Source` describe the collection's own origin, not each member's. `Collection.Series` currently uses collection `Provenance.Context` for shared context, with any direct member provenance retained as a separately attributed source. Local page, cell, and position values belong in separate Document.Source components. The conflict rule for overlapping contexts remains open.

## Open distinctions

- Define any future typical or archetype component type when a real workflow needs its contract. Its use suffix would be part of `ComponentType`; inheritance from an existing component would still require an explicit `InheritsFrom` reference.
- Define how assembly part roles, system connections, scene traits, hierarchy placement, and deliverable publication data are represented before publishing those type schemas.
- Decide whether a collection covers exact component versions, entities through their Identity components, or both for each type. The current Series schema covers exact component versions.
