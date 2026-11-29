# Repository guidance

For Strange Matter work in this repository, read `.agents/skills/strange-matter-v4/SKILL.md`, `Component_Schema/v4/Header_Schema/component_v4.schema.json`, and `docs/v4-component-model.md`. Use the V4 type schemas and category guide under `Component_Schema/v4/Component_Types/StrangeMatter/`. When working with a defined component type, read its schema in that library. For collection type decisions, read `docs/v4-collection-types.md`. Collection payloads point to the components they use; referenced components do not point to collections.

For JSON-to-ECS mappings or migrations, also read `.agents/skills/json-to-strange-matter-v4/SKILL.md`.

After changing any V4 type schema or the V4 envelope, run `python scripts/build_component_library.py` and commit both generated library files. Run `python scripts/build_component_library.py --check` before finishing; CI enforces this rule. Do not edit generated library files directly.
