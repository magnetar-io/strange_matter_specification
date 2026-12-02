# Meeting series in the combined example

The series entity begins with Identity and has a Collection.Series.Membership component classified as meeting series. Two meeting entities each have Identity, Meeting.Info, Recording.Video, Recording.Transcript, and follow-up Instruction components. There is no separate Entity.Classification component for these obvious kinds.

The [series membership](99-series-membership.json) lists exact versions in meeting order: six components for Meeting 1 and seven for Meeting 2. The array owns the sequence. None of its members points back to the series.

The fictional transcripts are inline Markdown. The recording URI values illustrate files on disk; no video is included. Each transcript's transcribed_from relation points to its exact recording version.

Meeting 2 adds [a third instruction](02-follow-up-3-room-requirement.json) to create a design requirement on the [Meeting Room program space](../program/30-space-02-meeting-room-program.json). Its requests_requirement_for relation names that exact program-space version. The [resulting requirement](../program/31-meeting-room-new-requirement.json) is on the space entity and has a result_of_instruction relation to the exact meeting instruction. The assignment is completed in this final-state example.

For the full cross-domain path and diagram, return to the [combined guide](../README.md).
