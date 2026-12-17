# MOLE

**Mapping Operations, Logic & Evidence**

MOLE is an Agent Skill (`$mole`) for understanding a codebase from source evidence.
Ask it where something is checked, trace a request, investigate a failure, or turn
a service into an interactive business-process map.

It is built for shell-enabled coding agents. The bundled Python engine, `molekit`,
inventories the repository, pages evidence to the agent, validates claims and
renders deliverables. The engine never calls an LLM. Findings stay tied to cited
source locations and distinguish what was observed, inferred, documented or left
unknown, so results remain reviewable as the code changes.

## Install

Copy the entire `skills/mole/` directory into your agent's skill location. Keep
`SKILL.md` at its root with `scripts/`, `molekit/`, `schemas/`, `references/`,
`assets/` and `LICENSE` beside it. The installed skill needs a shell and Python
3.11+. There is no pip, uv, npm, Node, Docker, MCP server, API key or network
setup required. Node 22+ and Chrome are needed only for the optional development
browser tests.

Check an installed copy from any directory using its absolute path:

```bash
python3 /absolute/path/to/mole/scripts/mole.py doctor --json
python3 /absolute/path/to/mole/scripts/mole.py --version
python3 /absolute/path/to/mole/scripts/mole.py --help
```

On Windows, use a Python 3.11+ interpreter and quote paths containing spaces. An
incomplete payload or unsupported interpreter returns an explicit error.

## Usage

Invoke `$mole` with a question, audience and scope. Examples: `$mole Where is JWT
checked?`, `$mole Explain verify_jwt`, `$mole Trace POST /complete`, `$mole
Investigate duplicate rewards`, `$mole Explain to me how this service works`.

Simple questions return a concise, sourced answer and no files. "Explain how this
service works" produces an interactive process map plus a short explanation. You
can request specific formats or scope a request to one file or directory.

The agent follows the bundled [agent protocol](skills/mole/references/agent-protocol.md)
and [delivery recipes](skills/mole/references/delivery-recipes.md): admit the goal
with `begin` outside the target repository, gather bounded source context with
`next` and `inspect`, submit revision-bound claims with `submit`, then use `check`
and `complete` to finish. After source changes, `diff` reports what moved and
`update` reuses unaffected knowledge while reopening affected work. The legacy v1
`start`/`finish` flow remains supported. See the [CLI reference](docs/cli-reference.md)
and [v2 delivery](docs/v2-delivery.md).

## Outputs

- **Markdown (always included):** workflow catalog, architecture, process pages,
  quality report and glossary when supplied.
- **Offline HTML:** a self-contained `explorer.html` with search, step details,
  evidence links, keyboard controls, zoom and browser-local edits.
- **draw.io:** a multipage `confluence/workflows.drawio` with stable IDs and
  internal page links.
- **Mermaid (optional):** a simplified `workflows.mmd` flow view.

Exports publish immutable generations under a dedicated output directory. Open
`MOLE-OPEN.html` or resolve `current.json`; the returned `output` points to the
active bundle. Previous generations stay intact, manual notes survive
regeneration, and conflicts with edited generated sections are reported.

Examples: [workflow catalog](docs/examples/workflows/README.md),
[offline explorer](docs/examples/workflows/explorer.html) and
[draw.io file](docs/examples/workflows/confluence/workflows.drawio).

## Limitations

- MOLE is Python-first. FastAPI/Starlette, Django, SQLAlchemy, asyncio and messaging
  patterns get structured extraction; other languages and documents get text review
  with less detail.
- MOLE reads source; it does not run target code, tests or migrations, install
  dependencies, access the network, or commit, push or publish anything. Dynamic
  dispatch, broker guarantees, deployment order and business rules may stay unknown
  or need confirmation from the agent or a human.
- The engine validates structure, provenance, freshness and output integrity. It
  does not prove an explanation is correct or useful; review the result.
- Secret redaction is heuristic. Review generated outputs before sharing them, and
  do not analyze code you are not allowed to expose.
- Diagrams are laid out automatically, so dense graphs can have crossing connectors.
  Use a narrower scope or detail view when needed. See the
  [security model](docs/security-model.md) for controls and boundaries.

## Development

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 tools/evaluate.py --output /tmp/mole-evaluation.json
python3 tools/package_skill.py --output /tmp/mole-review.zip
python3 tools/package_source.py --output /tmp/mole-source-review.zip
git diff --check
```

The test suite installs a copy of only the skill directory and exercises CLI
workflows with network and subprocess denial, persistence and update failures,
source and security boundaries, and Chrome interactions when available. Set
`MOLE_BROWSER_EXECUTABLE` to a Chrome executable for browser tests, and
`MOLE_DRAWIO_XSD` with `xmllint` for optional draw.io XSD validation. See
[contributing](CONTRIBUTING.md) for development guidance.

## License

Licensed under [Apache-2.0](LICENSE). The same license is included in the installed
skill payload.
