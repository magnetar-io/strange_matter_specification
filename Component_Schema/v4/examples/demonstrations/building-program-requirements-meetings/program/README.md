# Building program and requirement sources

This part of the combined example starts with [a requirements PDF asset](00-design-requirements-asset.json) and [a space-list CSV asset](01-space-list-asset.json). Each source document entity starts with Identity. Document.Asset carries the independently versioned file URI and its purpose in ComponentClassification.

The example has 20 standalone Requirement components extracted from the PDF. Each has Identity, a Requirement component classified as design requirement, and a Document.Source locator with a PDF page. Applicability is a payload value: building, area, or room. There is no repetitive Entity.Classification component.

The space list yields four Program.Space entities: Lobby, Meeting Room, Open Office, and Focus Room. Each has Identity, program values, a CSV cell locator, and independently versioned Room.Specification.Item components. The [Building Program membership](50-building-program-membership.json) selects the Public and Workplace department memberships; each department selects exact Program.Space versions with collection-local order keys. Membership points toward the spaces, never back from them.

Each room specification item extends its exact Program.Space version. Its payload holds only that item's values. Each `implements_requirement` relation names an exact Requirement version. An item can address several requirements, and every cross-component target stays in its `Instance.Relations`.

Meeting 2 adds [a requirement directly on the Meeting Room entity](31-meeting-room-new-requirement.json). It points to the exact [meeting instruction](../meetings/02-follow-up-3-room-requirement.json) that caused it. The [control-point specification item](30-space-02-meeting-room-spec-controls.json) cites this new requirement. Other specification items cite requirements extracted from the PDF. The new requirement has no PDF locator because its source is the meeting action.

The source file URIs are illustrative; no PDF or CSV bytes are included. A stored document asset could instead bind binary bytes to its ComponentVersionGUID and omit JSON Payload. The full relationship map is in the [combined guide](../README.md).
