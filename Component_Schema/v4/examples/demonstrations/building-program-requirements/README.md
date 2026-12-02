# Building program and requirements demonstration

This worked V4 example begins with two source documents and ends with room specifications that trace individual items to exact design requirements. The file URIs in the JSON are illustrative locations; no source PDF or CSV bytes are included in this repository.

## Source documents

- Design Requirements is an entity with Identity, Entity.Classification, and Document.Asset components. The asset has PayloadDataType application/pdf and classification design requirements document.
- Typical Space List is another entity with the same three component roles. Its asset has PayloadDataType text/csv and classification program space list.
- Identity is the first information component for each document. Document.Asset is the separately versioned source file, represented here by a URI. A binary store could hold the bytes instead and omit JSON Payload.

## Extraction and source location

The example creates 20 independently identified Requirement.Design components from the PDF. Each requirement entity starts with Identity and Entity.Classification. Its requirement component has an extracted_from relation to the exact PDF asset version. A sibling Document.Source component extends the exact requirement version, identifies the PDF in Provenance.Context, and records its page and requirement label in Payload. The extractor tool appears in the requirement component's provenance, not as the document's author.

The space-list importer creates four Program.Space components: Lobby, Meeting Room, Open Office, and Focus Room. Each entity also starts with Identity and Entity.Classification. Program.Space holds target count, net area per space, area unit, and occupancy. Its extracted_from relation targets the exact CSV asset version. Its Document.Source sibling records the row or cell range. No source-document GUID is duplicated in these payloads.

## Program hierarchy

The Building Program entity has Identity, Entity.Classification, and Collection.Hierarchy.Membership. Its membership lists two department collection components, Public and Workplace. Each department is a separate entity with its own Identity, Entity.Classification, and Collection.Hierarchy.Membership. Its membership lists the exact Program.Space versions in that department. The collection payloads own both membership and FractionalIndex order; program spaces have no collection back-pointer. A new hierarchy version can reorder or replace selected members without rewriting the spaces.

## Room specifications and requirement trace

Each Program.Space entity has one Room.Specification component. Its extends relation pins the exact Program.Space version it develops. Its payload contains named specification items and values. Each item has a local Key. An implements_requirement relation targets an exact Requirement.Design component version, and Qualifier.ItemKey names the item it supports. A specification item may cite more than one requirement; one requirement may support items in several rooms. A resolver checks that the ItemKey exists in the specification payload and that each relation target is a Requirement.Design version.

The relation kinds introduced by this demonstration have these meanings:

| Kind | Source component | Target | Meaning |
| --- | --- | --- | --- |
| extracted_from | Requirement.Design or Program.Space | Exact Document.Asset version | The component values were extracted from that source artifact version. |
| extends | Document.Source or Room.Specification | Exact value component version | Adds source location or room specification detail to that version. |
| implements_requirement | Room.Specification | Exact Requirement.Design version | One payload item addresses the requirement named by Qualifier.ItemKey. |

Relations point toward their sources. Collection membership points from the collection toward exact members. InheritsFrom is not used here because PDF extraction, program import, and room specification have different payload contracts and do not reuse one another's values.

## Follow a representative path

1. Open [the PDF asset](00-design-requirements-asset.json), [requirement R-05](10-requirement-05-statement.json), and [its PDF locator](10-requirement-05-source.json).
2. Open [the space-list asset](01-space-list-asset.json), [Meeting Room program values](30-space-02-meeting-room-program.json), and [its CSV locator](30-space-02-meeting-room-source.json).
3. Open [the Meeting Room specification](30-space-02-meeting-room-room-specification.json). Its video item points to R-05, and its acoustic item points to R-04.
4. Open [Public department membership](40-public-department-membership.json) and [Building Program membership](50-building-program-membership.json) to see how the space is reached from the program.

The individual JSON files are complete V4 component examples generated from the compact example library. The four new reusable type contracts are Document.Asset, Requirement.Design, Program.Space, and Room.Specification. This example shows four program spaces and 20 requirements; the same graph structure works for thousands of extracted requirements.
