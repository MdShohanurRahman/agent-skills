# agent-skills

A growing collection of [Agent Skills](https://agentskills.io) — folders of instructions and optional scripts/resources that compatible AI agents load on demand.

This repository follows the open [Agent Skills specification](https://agentskills.io/specification).

## Skills

| Skill | Description |
| --- | --- |
| [create-skill](skills/create-skill/) | Author new Agent Skills correctly: naming, descriptions, `SKILL.md` structure, progressive disclosure, and validation. |

## Layout

```text
skills/
└── <skill-name>/
    ├── SKILL.md        # required metadata + instructions
    ├── scripts/        # optional executable helpers
    ├── references/     # optional on-demand docs
    └── assets/         # optional templates / static files
```

Each skill directory name must match the `name` field in its `SKILL.md` frontmatter.

## Using a skill

Point your Agent Skills–compatible client at this repository or copy a skill folder into the location your client loads skills from. See the [client showcase](https://agentskills.io/clients) and product docs for install paths.

## Creating another skill

Start with [`skills/create-skill`](skills/create-skill/): it teaches agents (and humans) how to scaffold a standards-compliant skill. Validate a skill directory with:

```bash
python3 skills/create-skill/scripts/validate_skill.py skills/<skill-name>
```

## License

Apache License 2.0. See [LICENSE](LICENSE).
