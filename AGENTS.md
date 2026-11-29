# Repository guidance

For Strange Matter work in this repository, read `.agents/skills/strange-matter-v4/SKILL.md`, `Component_Schema/v4/Header_Schema/component_v4.schema.json`, and `docs/v4-component-model.md`. Use the V4 type schemas and category guide under `Component_Schema/v4/Component_Types/StrangeMatter/`. When working with a defined component type, read its schema in that library. For collection type decisions, read `docs/v4-collection-types.md`. Collection payloads point to the components they use; referenced components do not point to collections.

For JSON-to-ECS mappings or migrations, also read `.agents/skills/json-to-strange-matter-v4/SKILL.md`.

Edit compact V4 type contracts in `Component_Schema/v4/Component_Types/StrangeMatter/component-type-library.jsonl`, then run `python scripts/build_component_library.py` and commit any synchronized `HeaderSchemaVersion` values, generated standalone schemas, and the bundle. Edit compact example values in `Component_Schema/v4/examples/example-library.jsonl`, then run `python scripts/build_component_examples.py` and commit expanded samples. Run both build scripts with `--check` before finishing; CI enforces these rules. Do not edit generated schemas or examples directly.
