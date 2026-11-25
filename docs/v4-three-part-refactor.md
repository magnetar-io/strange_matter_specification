# Strange Matter V4: three-part component draft

This is a draft on `codex/core-schema-three-part`. V3.04 remains the current contract. The [V4 draft schema](../Component_Schema/v4/Header_Schema/component_v4.draft.schema.json) separates information by retrieval need while keeping the identifying header available without reading a payload.

## The three pieces

| Piece | Purpose | Returned by a compact component call? |
| --- | --- | --- |
| `Instance` | Identity, type, K classification, state, format, relationships, and component-specific location. It contains enough to find and select a component. | Yes |
| `Provenance` | Author, project, and common source context. It may be stored on the component or on an exact version of a collection shared by many members. | Separately, on request |
| `Payload` | The value or URI defined by the component type and producing app. | On request, independently of provenance |

`Instance` is required. `Provenance` and `Payload` are independently optional in the envelope, allowing API projections without changing the component's identity. An omitted piece means **not included in this representation**; it must not be interpreted as proof that the piece does not exist. API implementations should make that distinction explicit in their response contract.

## Collection-supplied provenance

A collection is an entity with a component whose `Instance.UsedAsA` is `Collection`. Its `Provenance` can hold facts shared by its members. A member retains its own `EntityGUID`, `ComponentGUID`, and `ComponentVersionGUID`. Its `Instance.Extends` can include the collection's `EntityGUID` for membership. When the member relies on shared provenance, `Instance.SharedProvenanceRef` names both the collection entity and the **exact collection component version** that carries it.

A resolver should fetch that exact version and check:

1. Its `Instance.EntityGUID` equals `SharedProvenanceRef.CollectionEntityGUID`.
2. Its `Instance.ComponentVersionGUID` equals `SharedProvenanceRef.CollectionComponentVersionGUID`.
3. Its `Instance.UsedAsA` is `Collection`.
4. Its `Provenance` is available, and the member's `Extends` includes the collection entity when membership is asserted there.

The reference establishes which data to resolve. UUIDs alone do not authenticate bytes or prove that a publisher is trusted; integrity and access control remain transport or future protocol concerns. A collection's new version must not silently replace the referenced version. Members can deliberately move to the new version by publishing new component versions.

For the recording example, the Team Meetings series is a collection entity. Meeting 2 is a distinct entity; its recording and transcript components share the meeting `EntityGUID` and reference the collection. Meeting 3 has another entity GUID and references the same collection. The readable `Series` label and component-level `fractionalIndex` remain independent of the collection reference.

## Placement of V3 fields

| V3.04 root field | V4 draft placement | Reason |
| --- | --- | --- |
| `ComponentType`, `SchemaVersion`, `UsedAsA`, `KomponentClassfication`, `Status`, `EntityGUID`, `ComponentGUID`, `ComponentVersionGUID`, `PayloadDataType` | `Instance` (required) | Select and identify without fetching other pieces. |
| `Name`, `Number`, `Date`, `ForeignIDs`, `Assignment`, `SpatialContext`, `Series`, `fractionalIndex`, `Extends` | `Instance` (optional) | These can identify, order, or relate a particular component or entity. |
| `Context.Document.LocalContext`, `PositionReference`, and a component-specific path/document | `Instance.Locator` | A page, region, or file may distinguish one member from another. |
| `AuthorIdentifier`, shared project fields, and shared source `Context` | `Provenance` (direct or collection-supplied) | These can be retrieved separately and reused across members. |
| `Payload` | `Payload` | Its contract remains with the type publisher or app. |

V3's `Context` needs a data-aware migration. Move facts common to a collection into that collection's `Provenance.Context`. Move a component's unique file/page/position into `Instance.Locator`. A component that cannot rely on a collection can carry direct `Provenance`. Do not discard a field merely because it has no home in a given collection. `ForeignIDs` stay on `Instance` because they can identify a specific component or entity in an outside system.

The draft permits direct `Provenance` and `SharedProvenanceRef` together. They are separately attributed sources, not an implicit deep merge. A producer and consumer need a defined conflict rule before treating them as one flattened provenance record.

## API projections (illustrative)

The schema defines JSON shapes, not routes. A compact component response can return `Instance` and `Payload` while omitting `Provenance`. A separate provenance response can return the direct `Provenance` and resolve `SharedProvenanceRef` through the collection. A collection response can return its own `Instance` and `Provenance`. A client can select by `Instance.ComponentType`, `Instance.KomponentClassfication`, and `Instance.PayloadDataType` before requesting either provenance or payload content.

## Questions for the next revision

- Define whether a component without direct or shared provenance is valid in production. The draft permits it.
- Define the conflict and override policy when both direct and collection provenance contain the same field.
- Decide whether collection references need a digest or signature when components cross trust boundaries.
- Decide whether `Payload` presence must be explicit in API responses so omission cannot be confused with a stored JSON `null`.
- Migrate V3 type schemas only after the V4 envelope and field placement are agreed; existing V3 types still validate against V3.04.
