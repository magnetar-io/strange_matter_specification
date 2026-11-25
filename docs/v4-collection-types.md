# V4 collection type boundaries

`UsedAsA` is expressed as a segment of the publisher-qualified `ComponentType` string, not as a separate JSON property. A type under `StrangeMatter.Collection.*` identifies a collection and defines what membership means and how its payload is interpreted. For an archetypal program with its own type contract, a name such as `StrangeMatter.Collection.Program.Archetype` carries the use role in the type itself; its type schema must require that exact full string. A K classification names a specific representation or application within that type. Create a new type when its use role or payload contract needs distinct selection or interpretation. Reuse a generic type such as `StrangeMatter.Collection.Hierarchy` when a building program simply follows that same hierarchy contract and does not claim archetype semantics.

## Every collection is an entity

Create the collection entity's `StrangeMatter.Entity.Identity` component first. Its payload holds the name, number, aliases, and initial human-facing description. Then publish a `StrangeMatter.Collection.*` component on the **same `EntityGUID`**. The collection component's payload expresses its members and type-specific relationships. Additional components on that entity can describe placement, requirements, geometry, status, or other independently useful information.

For example, a door can be an assembly entity. Its Identity component establishes the door and carries the user's door name or number. A future `StrangeMatter.Collection.Assembly` component on that entity would identify its parts and their assembly roles. A placement component on the same entity can say where the door is placed. The assembly payload should not become a catch-all for placement or every other fact about the door.

Collection payloads point to the components they use; the referenced components never need to know which collections include them. `Extends` targets an entity being augmented, and `InheritsFrom` reuses a component of the same type; neither field is a collection member list. A collection's header identifies its kind, classification, identity, and payload format without opening the payload. The membership and relationship values belong in its payload. Services may index those references at ingestion for fast reverse lookup.

## Type families

[Collection.Series](../Component_Schema/v4/Component_Types/StrangeMatter/Collections/StrangeMatter.Collection.Series.schema.json) and [Collection.Hierarchy](../Component_Schema/v4/Component_Types/StrangeMatter/Collections/StrangeMatter.Collection.Hierarchy.schema.json) have published V4 draft type schemas. The other names below are design candidates; define their payloads with a real producer before creating schemas.

| Candidate `ComponentType` | Distinct payload contract to define |
| --- | --- |
| `StrangeMatter.Collection.Series` | Ordered or labeled entries in a named sequence; the current schema is an array of exact component-version references with optional member labels. |
| `StrangeMatter.Collection.Assembly` | Parts and their roles in an assembled thing. The assembly's placement and other properties can be separate components. |
| `StrangeMatter.Collection.System` | Connected elements, connection meaning, and any meaningful flow or calculation order. An ordered list alone may not express the topology. |
| `StrangeMatter.Collection.Group` | Members plus an assertion or trait that the group makes about them. If no assertion exists, assess whether another collection type already covers the use. |
| `StrangeMatter.Collection.Deliverable` | A named, intentionally selected set of component versions with deliverable or publication semantics. |
| `StrangeMatter.Collection.Scene` | Members plus scene or presentation traits used to bring them together. |
| `StrangeMatter.Collection.Hierarchy` | Parent-child entries with exact member-version references and `FractionalIndex` sibling order keys. A building program is one K-classified use. Relative placement, if needed, belongs in a spatial or placement component. |

These contracts may use arrays, objects, trees, or graphs. Do not force them into the Series array shape merely because they are collections. If two proposed types turn out to have the same payload contract and semantics, use one type with different K classifications. A hierarchy's order key belongs to its payload entry, because it expresses the position of a member within that particular hierarchy; referenced members have no order field or back-pointer.

## Provenance scope

A collection component's `Provenance` always describes that **collection component**. Its type may also declare that selected context facts are shared with listed components; coverage alone does not make every provenance field inheritable. In particular, the collection's `AuthorIdentifier` does not become the author of each member. `Collection.Series` currently uses collection `Provenance.Context` for shared project or source context, with any direct member provenance retained as a separately attributed source. The conflict rule for overlapping contexts remains open.

## Open distinctions

- Define the payload and behavior of a future `StrangeMatter.Collection.Program.Archetype` type before publishing its schema. Its `Archetype` segment would be part of `ComponentType`, never a separate `UsedAsA` value or a K classification substitute.
- Define how assembly part roles, system connections, scene traits, hierarchy placement, and deliverable publication data are represented before publishing those type schemas.
- Decide whether a collection covers exact component versions, entities through their Identity components, or both for each type. The current Series schema covers exact component versions.
