# Building program, requirements, and meetings

This combined V4 demonstration follows two early design documents into a building program, then shows a meeting action adding a new requirement to one program space. The PDF, CSV, and recording URIs are illustrative; no source media bytes are included.

![Relationship map](relationship-map.svg)

## Read the graph

- [Program and source documents](program/README.md) contains the requirements PDF, space-list CSV, 20 extracted design requirements, four program spaces, two department collections, the building program, source locators, and room specifications.
- [Meeting series](meetings/README.md) contains two meeting entities, fictional transcripts, recordings, and follow-up instructions.
- The PDF and CSV assets are independently versioned components. Each extracted requirement or program space points to the exact source asset version. Document.Source supplies a page or cell location for each extracted value.
- The Building Program membership points to Public and Workplace department memberships. Each department membership points to exact Program.Space versions. Spaces never carry collection back-pointers.
- Meeting 2's [room-requirement instruction](meetings/02-follow-up-3-room-requirement.json) points to the [Meeting Room program space](program/30-space-02-meeting-room-program.json). The [new requirement](program/31-meeting-room-new-requirement.json) on that space points back to the exact instruction version. A separate [control-point specification item](program/30-space-02-meeting-room-spec-controls.json) cites the new requirement through its `Instance.Relations`.

The instruction has Meeting 2's `Instance.EntityGUID` (`019c0000-0000-7000-8000-000000001015`). The new requirement and control-point specification item have the Meeting Room space's `Instance.EntityGUID` (`019d0000-0000-7000-8000-0000000020dd`). The requirement therefore describes the space; its `result_of_instruction` relation records which meeting action produced it.

| Diagram arrow | Source component | `Instance.Relations[].Scope` | `Instance.Relations[].Kind` | Exact `Target.ComponentGUID` / `Target.ComponentVersionGUID` |
| --- | --- | --- | --- | --- |
| R1 | Meeting 2 instruction | `component` | `requests_requirement_for` | `019d0000-0000-7000-8000-0000000020e2` / `019d0000-0000-7000-8000-0000000020e3` (Program.Space) |
| R2 | New requirement | `component` | `result_of_instruction` | `019e0000-0000-7000-8000-000000000001` / `019e0000-0000-7000-8000-000000000002` (instruction) |
| R3 | Control-point specification item | `component` | `extends` | `019d0000-0000-7000-8000-0000000020e2` / `019d0000-0000-7000-8000-0000000020e3` (Program.Space) |
| R4 | Control-point specification item | `component` | `implements_requirement` | `019e0000-0000-7000-8000-000000000003` / `019e0000-0000-7000-8000-000000000004` (new requirement) |

All four relation entries also have `Qualifier: null`. The exact target pair is part of the source component's `Instance` header, not its payload. The instruction's payload describes the work and assignee; the requirement and specification payloads hold their values.

## Classification choice

Requirement is the reusable component type. Its ComponentClassification says design requirement in this example; an inspection requirement could use the same type and a different classification when its statement contract fits. Applicability (building, area, or room) is a payload value. Requirement.Design remains available only to read historical V4 data.

These example entities start with Identity. They do not add Entity.Classification when the stable kind is already discoverable from the following component's type and classification. Add an Entity.Classification component only for a separate entity-wide taxonomy that needs its own authorship or version history.

## Action versus decision

StrangeMatter.Instruction fits the meeting action because it assigns work, tracks completion, and names the program space that should receive a requirement. A meeting decision with no requested work would need a different contract; this example does not label every discussion point an instruction. The new requirement's result_of_instruction relation records the result without copying instruction data into the requirement payload.

The SVG is a conceptual map. The JSON files and exact GUID references are the normative example; the diagram groups the 20 PDF requirements and four spaces for readability.
