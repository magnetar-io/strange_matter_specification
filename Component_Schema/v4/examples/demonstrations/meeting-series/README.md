# Meeting series demonstration

This worked V4 example shows a series collection and two complete meeting entities. Open the numbered JSON files in order: the series Identity and Classification establish the collection entity, each meeting Identity establishes a separate meeting entity, and the final Series.Membership component selects the exact versions to include.

Each meeting has Meeting.Info for time, agenda, and summary; Recording.Video for a file URI; Recording.Transcript for a fictional Markdown transcript; and two independently versioned Instruction components classified as meeting follow-up tasks. The recording file URIs are illustrative local-disk locations. No media files are included. The transcript text is fictional and stored inline.

The membership array groups the first meeting's seven component versions before the second meeting's seven versions. MemberLabel explains each entry's role for readers; the labels are not the entity's identity. The collection's Payload owns all membership references. None of the meeting components points back to the series. Publishing another Series.Membership version is how a producer adds or reorders covered components without modifying them.

Each transcript has a component-scope relation of kind transcribed_from to that meeting's exact Recording.Video version. In this demonstration, transcribed_from means the transcript was generated using the media represented by that version; it does not imply payload inheritance or collection membership. The transcript's Provenance separately identifies the initiating agent and producing tool. Each follow-up instruction is on its meeting entity, so its payload contains work, recipient, and workflow state without target GUIDs.

The Series.Membership component type is generic; its ComponentClassification is meeting series. The filename ending .schema.json identifies a JSON Schema document in the type library and is not part of any ComponentType value. Meeting.Info has its own type schema because its meeting facts are independently useful and versioned. The transcript and video payloads use existing recording contracts.
