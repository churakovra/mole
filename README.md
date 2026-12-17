# MOLE

**Dig deeper. Understand better.**

MOLE (**Mapping Operations, Logic & Evidence**) is an Agent Skill (`$mole`) for understanding a codebase from source evidence. Ask where something is checked, trace a request, investigate a failure, or turn a service into an interactive process map.

The bundled Python engine `molekit` inventories the repository, pages evidence to the agent, validates claims, and renders deliverables. It never calls an LLM; findings stay tied to cited source locations.

## Install

Copy the entire `skills/mole/` directory into your agent's skill location. Keep `SKILL.md`, `scripts/`, `molekit/`, `schemas/`, `references/`, `assets/` and `LICENSE` together.

Requires a shell and Python 3.11+. No pip, uv, npm, Docker, MCP server, API key or network setup. Node 22+ and Chrome are only needed for optional development browser tests.

```bash
python3 /absolute/path/to/mole/scripts/mole.py doctor --json
python3 /absolute/path/to/mole/scripts/mole.py --version
```

## Usage

Invoke `$mole` with a question, audience and scope:

- `$mole Where is JWT checked?`
- `$mole Trace POST /complete`
- `$mole Investigate duplicate rewards`
- `$mole Explain to me how this service works`

Simple questions return a sourced answer and no files. "Explain how this service works" produces an interactive process map. The agent follows the bundled [agent protocol](skills/mole/references/agent-protocol.md); see the [CLI reference](docs/cli-reference.md) for details.

## Outputs

- Markdown: workflow catalog, architecture, process pages, quality report and glossary.
- Offline HTML explorer: `explorer.html` with search, evidence links, keyboard controls and browser-local edits.
- draw.io: multipage `confluence/workflows.drawio` with stable IDs and internal links.
- Optional Mermaid flow view.

Examples: [workflow catalog](docs/examples/workflows/README.md), [offline explorer](docs/examples/workflows/explorer.html), [draw.io](docs/examples/workflows/confluence/workflows.drawio).

## Limitations

- Python-first: FastAPI/Starlette, Django, SQLAlchemy, asyncio and messaging patterns get structured extraction; other languages get text review with less detail.
- MOLE reads source only: it does not run target code, tests or migrations, install dependencies, use the network or publish anything.
- Secret redaction is heuristic. Review outputs before sharing; see the [security model](docs/security-model.md).

## Development

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 tools/evaluate.py --output /tmp/mole-evaluation.json
python3 tools/package_skill.py --output /tmp/mole-review.zip
python3 tools/package_source.py --output /tmp/mole-source-review.zip
```

Licensed under [Apache-2.0](LICENSE).
