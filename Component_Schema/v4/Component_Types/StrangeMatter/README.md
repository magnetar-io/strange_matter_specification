# Strange Matter V4 component types

This library contains Strange Matter-published V4 type contracts and their generated schemas. Other publishers can define their own types against the [V4 envelope](../../Header_Schema/component_v4.schema.json). Each type schema constrains the envelope's `Instance` fields, and constrains `Payload` only when Strange Matter owns that payload contract. A type's publisher-qualified `ComponentType` is its stable identity; directory names are for navigation.

The `ComponentType` value combines publisher, reusable contract, and a final use segment. `StrangeMatter.Collection.Hierarchy.Membership` names a Strange Matter collection used as a hierarchy; `IFC.BRep.Instance` and `IFC.BRep.Typical` illustrate B-rep geometry components used as instances or reusable typicals across walls, doors, and other subjects. Each type schema requires its complete value. A building program can use the hierarchy type and identify its specific application through component classification. The type name itself creates no reference to another component.

Create a type contract when a real workflow needs a reusable contract. Edit the compact [JSONL type library](component-type-library.jsonl): each line contains one type's explicit `HeaderSchemaVersion`, `ComponentType`, type `SchemaVersion`, and type-specific `Header` constraints, `Payload` schema when owned here, optional Provenance constraints, and definitions. It does not duplicate universal header field definitions; the build adds them by reference and inserts the exact header-version constraint into each generated type schema. A normal build synchronizes the JSONL version values when the global header version changes; `--check` rejects a mismatch. Run `python scripts/build_component_library.py` from the repository root to generate the standalone schemas in their domain directories and the [combined validator library](component-type-library.schema.json). Do not edit generated schemas. `python scripts/build_component_library.py --check` fails on drift. Full example instances are generated from [compact example records](../../examples/example-library.jsonl) by `python scripts/build_component_examples.py`; the build supplies `HeaderSchemaVersion`, type `SchemaVersion`, and universal optional fields. See the [schema governance guide](../../../../docs/v4-schema-governance.md).

Every current Strange Matter type schema constrains `Instance.InheritsFrom.ComponentType` to its own `ComponentType` value. A future type family with compatible use variants can instead allow an explicit list of source types. For example, both `IFC.BRep.Instance` and `IFC.BRep.Typical` could allow either B-rep source type if they share a payload contract. A matching prefix alone does not grant compatibility. A consumer must also resolve the referenced `ComponentVersionGUID` and verify the target's actual type, identity, and acyclic inheritance chain. `InheritsFrom` is component-to-component value reuse; each `Relations` entry states its entity or component scope and its kind, including entity extension, supersession of either a whole entity or one component version, and `sub_entity_of` for a child entity's structural parent.

| Directory | Scope |
| --- | --- |
| `Identity/` | First component for each new entity; human-facing identity and separate entity classification payloads. |
| `Deprecated/` | Historical V4 type contracts retained for validation; do not emit new instances. |
| `Agents/` | Optional agent-facing explanations that extend an entity or exact component version. |
| `Collections/` | Collection types with distinct membership and relationship payload contracts. |
| `Spatial/` | Spatial containment and location context on an entity. |
| `Documents/` | Document or source-resource context for whole entities or exact component versions. |
| `Recordings/` | Capture sessions, media tracks, events, logs, transcripts, and transcript provenance. |
| `Views/` | View-specific geometry and representations. |
| `Drawings/` | Drawing and sheet compositions. |
| `Issues/` | Issues and workflow data. |
| `Instructions/` | Work requests, assignees, execution progress, and outcomes. |
| `Meetings/` | Meeting-specific records distinct from recording media. |
| `Geometry/` | Generic 3D placement of exact representation versions; future reusable 2D and 3D geometry contracts. |
| `Specifications/`, `Requirements/`, `Programs/` | Their respective domain data. |

| Type schema | Current `Instance.ComponentClassification` values | Output or use |
| --- | --- | --- |
| [Entity.Identity](Identity/StrangeMatter.Entity.Identity.schema.json) | `entity identity` | Establishes a new entity with a name, number, or initial attributes in its payload |
| [Entity.Classification](Identity/StrangeMatter.Entity.Classification.schema.json) | `entity classification` | Classifies the entity through a value and optional scheme in its payload; shares the Identity component's `EntityGUID` |
| [Agent.Description](Agents/StrangeMatter.Agent.Description.schema.json) | `agent description` | Markdown explanation that explicitly extends an entity or exact component version |
| [Meeting.Info](Meetings/StrangeMatter.Meeting.Info.schema.json) | `meeting information` | Meeting time, agenda, location, and summary, separate from Identity, media, transcripts, and instructions |
| [Instruction](Instructions/StrangeMatter.Instruction.schema.json) | Work-specific labels such as `Revit wall creation instruction` | Work request, person/agent/company/tool recipient, workflow status, and result in its payload |
| [Collection.Series.Membership](Collections/StrangeMatter.Collection.Series.Membership.schema.json) | `meeting series` | An array of exact covered component-version references in `Payload` |
| [Collection.Hierarchy.Membership](Collections/StrangeMatter.Collection.Hierarchy.Membership.schema.json) | `building program hierarchy` and other hierarchies | Parent-child entries and sibling `FractionalIndex` keys in `Payload` |
| [Collection.View.2D.Membership](Collections/StrangeMatter.Collection.View.2D.Membership.schema.json) | `floor plan orthographic` and other 2D presentations | Exact versions displayed in a 2D view |
| [Collection.View.3D.Membership](Collections/StrangeMatter.Collection.View.3D.Membership.schema.json) | `3D orthographic`, `3D perspective camera` | Exact versions displayed in a 3D view |
| [Collection.Sheet.Membership](Collections/StrangeMatter.Collection.Sheet.Membership.schema.json) | `architectural drawing sheet` and other sheet uses | Placed component versions grouped into display layers on a page |
| [Collection.File.Membership](Collections/StrangeMatter.Collection.File.Membership.schema.json) | `Revit model file export`, `PDF document export`, and other source-file kinds | Complete component manifest for one source file under a declared export contract |
| [Spatial.Context](Spatial/StrangeMatter.Spatial.Context.schema.json) | `spatial context` | Spatial entity links and ordered paths in its own `Instance.Relations` |
| [Document.Asset](Documents/StrangeMatter.Document.Asset.schema.json) | Source document use, such as `design requirements document` or `program space list` | PDF, CSV, or spreadsheet source bytes via URI or binary store |
| [Requirement.Design](Requirements/StrangeMatter.Requirement.Design.schema.json) | Building, area, or space design requirement | One independently versioned requirement statement |
| [Program.Space](Programs/StrangeMatter.Program.Space.schema.json) | `program space` | Target space count, area, and occupancy |
| [Room.Specification](Specifications/StrangeMatter.Room.Specification.schema.json) | `room specification` | Items and exact requirement links layered onto a program space |
| [Document.Source](Documents/StrangeMatter.Document.Source.schema.json) | `document source` | Source resource in Provenance, entity-wide subject from `EntityGUID` or exact component target from `extends`, local context in Payload |
| [Recording.Session](Recordings/StrangeMatter.Recording.Session.schema.json) | `meeting recording session`, `narration recording session` | Session metadata |
| [Recording.Video](Recordings/StrangeMatter.Recording.Video.schema.json) | `screen capture video`, `review video` | Screen and review video |
| [Recording.Audio](Recordings/StrangeMatter.Recording.Audio.schema.json) | `microphone audio`, `system audio` | Audio tracks |
| [Recording.EventStream](Recordings/StrangeMatter.Recording.EventStream.schema.json) | `recording event stream` | Recorder events |
| [Recording.CaptureJournal](Recordings/StrangeMatter.Recording.CaptureJournal.schema.json) | `capture journal` | Capture state and segment record |
| [Recording.DiagnosticLog](Recordings/StrangeMatter.Recording.DiagnosticLog.schema.json) | `native capture diagnostic log` | Capture diagnostics |
| [Recording.Transcript](Recordings/StrangeMatter.Recording.Transcript.schema.json) | `timed structured transcript`, `readable transcript` | Transcript representations |
| [Recording.TranscriptProvenance](Recordings/StrangeMatter.Recording.TranscriptProvenance.schema.json) | `transcript generation metadata` | Transcript generation details |
| [Geometry.Placement](Geometry/StrangeMatter.Geometry.Placement.schema.json) | `2D curve placement`, `solid placement`, or other reusable element geometry uses | A 4-by-4 transform for one exact geometric representation version |
| [Geometry.Mesh.OpenUSD.Typical](Geometry/StrangeMatter.Geometry.Mesh.OpenUSD.Typical.schema.json) and [Instance](Geometry/StrangeMatter.Geometry.Mesh.OpenUSD.Instance.schema.json) | Specific mesh use, such as `door panel mesh` | OpenUSD mesh representation in local coordinates; a typical can be reused by instance components |
| [Geometry.BRep.STEP.Typical](Geometry/StrangeMatter.Geometry.BRep.STEP.Typical.schema.json) and [Instance](Geometry/StrangeMatter.Geometry.BRep.STEP.Instance.schema.json) | Specific B-rep use | STEP B-rep representation in local coordinates; distinct from a tessellated OpenUSD mesh |
| [View.2D.DisplaySettings](Views/StrangeMatter.View.2D.DisplaySettings.schema.json) | 2D presentation uses | Rules for direct members of a pinned 2D view membership version |
| [View.3D.DisplaySettings](Views/StrangeMatter.View.3D.DisplaySettings.schema.json) | 3D presentation uses | Rules and optional camera for a pinned 3D view membership version |
| [View.GeometricScope](Views/StrangeMatter.View.GeometricScope.schema.json) | Full orthographic view names | Geometric extent and coordinate scope that constrains a view |
| [Sheet.PageGeometry](Drawings/StrangeMatter.Sheet.PageGeometry.schema.json) | `sheet page geometry` | Sheet page bounds, printable bounds, units, and coordinate system |

Create an Identity component first for every new entity, including a collection entity. All later components reuse its `EntityGUID`. Publish Entity.Classification when the entity's kind matters; its payload owns that value, while each component's header classification describes only that component's use or representation. The recording type schemas leave `Payload` unconstrained because the recording app owns those structures. Their component classifications and media types remain in `Instance`, allowing selection without opening data. The view geometric scope and sheet page geometry types define their own payload structures. View.GeometricScope uses global 3D polygonal footprint regions and viewing direction. Future reusable element geometry representations use local coordinates; Geometry.Placement locates each exact version in 3D. A 2D representation lies in its local z=0 plane and receives a 3D placement like any 3D representation. `StrangeMatter.Collection.Series.Membership` requires a `Payload` array; `StrangeMatter.Collection.View.2D.Membership`, `StrangeMatter.Collection.View.3D.Membership`, `StrangeMatter.Collection.Sheet.Membership`, `StrangeMatter.Collection.File.Membership`, and `StrangeMatter.Collection.Hierarchy.Membership` require type-specific payload objects. Each type value identifies the component's publisher, kind, and use. The covered components do not carry collection references, series labels, or hierarchy order keys. Except for collection membership payloads, put entity and component references in `Instance.Relations` or `InheritsFrom`, never in a component's payload. `Relations` do not substitute for exact collection member references. See the [collection-type design guide](../../../../docs/v4-collection-types.md) before adding another collection schema.
