# Strange Matter V4: three-part component draft

This is a draft on `codex/core-schema-three-part`. V3.04 remains the current contract. The [V4 draft schema](../Component_Schema/v4/Header_Schema/component_v4.draft.schema.json) separates information by retrieval need while keeping the identifying header available without reading a payload.

## The three pieces

| Piece | Purpose | Returned by a compact component call? |
| --- | --- | --- |
| `Instance` | Identity, type, K classification, state, format, relationships, and component-specific location. It contains enough to find and select a component. | Yes |
| `Provenance` | Author, project, and common source context. It may be stored on a component or on a collection that declares which component versions it covers. | Separately, on request |
| `Payload` | The value or URI defined by the component type and producing app. | On request, independently of provenance |

`Instance` is required. `Provenance` and `Payload` are independently optional in the envelope, allowing API projections without changing the component's identity. An omitted piece means **not included in this representation**; it must not be interpreted as proof that the piece does not exist. API implementations should make that distinction explicit in their response contract.

## Collection-supplied provenance: direction of references

**The collection points to the components it covers. Covered components never point to their collection.** This is the source direction for a collection component: it declares the existing component versions whose common context it supplies. A covered component can be created, fetched, and validated without knowing that a collection will later include it.

A collection is an entity with a component whose `Instance.UsedAsA` is `Collection`. Its `Instance.CoveredComponents` contains exact `{ ComponentGUID, ComponentVersionGUID }` pairs. Its `Provenance` applies to those listed versions. An optional `MemberLabel` on each pair can say `Meeting 2`; the collection's `Instance.Name` can say `Team Meetings`. The covered component carries no collection GUID, collection version, series name, or inherited-provenance pointer. `Extends` on an ordinary component remains available for links to **its own source entities**, not collection membership.

To answer a provenance request for a component version, a resolver needs a reverse index over collection components' `CoveredComponents` arrays. It should find collections listing both the requested `ComponentGUID` and `ComponentVersionGUID`, then check that each candidate has `UsedAsA: "Collection"` and retrievable `Provenance`. A collection's new version can change coverage or provenance without changing any covered component. Multiple collections may cover the same component version; the API must identify each source rather than silently merge conflicting claims.

The references establish which versions are covered. UUIDs alone do not authenticate bytes or prove that a publisher is trusted; integrity and access control remain transport or future protocol concerns. JSON Schema validates the reference shapes but cannot prove that a listed component exists or that the collection's claims are true.

For the recording example, the Team Meetings series is a collection entity. Meeting 2 is a distinct entity; its recording and transcript components share the meeting `EntityGUID` but contain no collection reference. The collection lists each covered recording and transcript version. Meeting 3 has another entity GUID, and a later collection version can list its components too. A component-level `fractionalIndex` can still express order without identifying the collection.

## Placement of V3 fields

| V3.04 root field | V4 draft placement | Reason |
| --- | --- | --- |
| `ComponentType`, `SchemaVersion`, `UsedAsA`, `KomponentClassfication`, `Status`, `EntityGUID`, `ComponentGUID`, `ComponentVersionGUID`, `PayloadDataType` | `Instance` (required) | Select and identify without fetching other pieces. |
| `Name`, `Number`, `Date`, `ForeignIDs`, `Assignment`, `SpatialContext`, `fractionalIndex`, `Extends` | `Instance` (optional) | These can identify, order, or relate a particular component or entity without naming its collections. |
| `Series` | Collection `Instance.Name` plus optional `CoveredComponents[].MemberLabel` | Series identity and the value of a covered component belong to the collection that declares coverage. |
| `Context.Document.LocalContext`, `PositionReference`, and a component-specific path/document | `Instance.Locator` | A page, region, or file may distinguish one member from another. |
| `AuthorIdentifier`, shared project fields, and shared source `Context` | `Provenance` (direct or collection-supplied) | These can be retrieved separately and reused across members. |
| `Payload` | `Payload` | Its contract remains with the type publisher or app. |

V3's `Context` needs a data-aware migration. Move facts common to a collection into that collection's `Provenance.Context`. Move a component's unique file/page/position into `Instance.Locator`. A component that cannot rely on a collection can carry direct `Provenance`. Do not discard a field merely because it has no home in a given collection. `ForeignIDs` stay on `Instance` because they can identify a specific component or entity in an outside system.

The draft permits a component's direct `Provenance` and one or more covering collections' `Provenance` together. They are separately attributed sources, not an implicit deep merge. A producer and consumer need a defined conflict rule before treating them as one flattened provenance record.

## API projections (illustrative)

The schema defines JSON shapes, not routes. A compact component response can return `Instance` and `Payload` while omitting `Provenance`. A separate provenance response can return direct `Provenance` and provenance from collections found through the reverse coverage index. A collection response returns its own `Instance.CoveredComponents` and `Provenance`. A client can select by `Instance.ComponentType`, `Instance.KomponentClassfication`, and `Instance.PayloadDataType` before requesting either provenance or payload content.

## Questions for the next revision

- Define whether a component without direct provenance or coverage from a collection is valid in production. The draft permits it.
- Define the conflict and override policy when direct provenance or multiple collections assert the same field.
- Decide whether collection coverage claims need a digest or signature when components cross trust boundaries.
- Decide whether `Payload` presence must be explicit in API responses so omission cannot be confused with a stored JSON `null`.
- Migrate V3 type schemas only after the V4 envelope and field placement are agreed; existing V3 types still validate against V3.04.
