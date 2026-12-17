"""Local engine CLI. Target code is read as data and never executed."""

import argparse
import json
import sys
import traceback
import uuid
from pathlib import Path

from molekit import __version__
from molekit.errors import MoleError
from molekit import pipeline


class InvalidRequest(Exception):
    """An invalid command line."""


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise InvalidRequest(message)


def emit(payload):
    print(json.dumps(payload, sort_keys=True))


def failure(code, message, action, diagnostic_id=None):
    error = {"code": code, "message": message[:2000],
             "recoverable": code not in {'INTERNAL_ERROR', 'STATE_CORRUPT', 'OUTPUT_CORRUPT', 'SCHEMA_MISMATCH',
                                         'PYTHON_UNSUPPORTED', 'PAYLOAD_INCOMPLETE'},
             "suggestedAction": action}
    if diagnostic_id:
        error['diagnosticId'] = diagnostic_id
    emit({
        "protocolVersion": "1.0", "status": "FAILED", "nextAction": action,
        "ok": False,
        "error": error,
    })


def save_diagnostic(workspace, exc):
    """Record engine frame locations, never exception text, source or locals."""
    diagnostic_id = uuid.uuid4().hex
    payload = Path(__file__).resolve().parent
    frames = [{'module': Path(frame.filename).name, 'line': frame.lineno, 'function': frame.name}
              for frame in traceback.extract_tb(exc.__traceback__)
              if Path(frame.filename).resolve().parent == payload]
    try:
        from molekit.workspace import locked, atomic_json
        root = Path(workspace).absolute()
        with locked(root):
            diagnostics = root / '.diagnostics'
            if diagnostics.is_symlink():
                return diagnostic_id
            diagnostics.mkdir(mode=0o700, exist_ok=True)
            atomic_json(diagnostics / (diagnostic_id + '.json'), {'diagnosticId': diagnostic_id,
                        'engineVersion': __version__, 'exceptionType': type(exc).__name__, 'frames': frames})
    except (OSError, MoleError):
        pass
    return diagnostic_id


def main(argv=None):
    parser = Parser(prog="mole", description="MOLE local evidence engine.")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    doctor = commands.add_parser("doctor", help="Check the bundled Python runtime.")
    doctor.add_argument("--json", action="store_true", help="Emit machine-readable diagnostics.")
    summaries = {
        "start": "Start or resume a v1 analysis session.",
        "begin": "Start or resume a goal-bound v2 investigation.",
        "next": "Return the highest-priority pending task.",
        "inspect": "Read paginated source context for a task.",
        "submit": "Submit validated semantic claims for a task.",
        "status": "Read the current session checkpoint.",
        "check": "Assess goal requirements and output readiness.",
        "complete": "Validate the answer and publish requested artifacts.",
        "finish": "Compile a v1 session into output bundles.",
        "export": "Alias for finish.",
        "diff": "Report source changes since the last update.",
        "update": "Refresh changed source and affected work.",
    }
    for name in ("start", "begin", "next", "inspect", "submit", "status", "check", "complete", "finish", "export", "diff", "update"):
        command = commands.add_parser(name, help=summaries[name])
        command.add_argument("--workspace", required=True)
        command.add_argument("--json", action="store_true")
        if name in ("start", "begin"):
            command.add_argument("--repo", required=True)
        if name == 'begin':
            command.add_argument('--request', required=True, help='One versioned request JSON with its nested deliverable contract.')
        if name not in ('start', 'begin'):
            command.add_argument('--request-id', help='Select a v2 investigation; otherwise use the active request.')
        if name == "start":
            command.add_argument("--mode", choices=("quick", "standard", "deep"), default="standard")
            command.add_argument("--scope", default="repository")
        if name == "inspect":
            command.add_argument("--task", required=True)
            command.add_argument("--budget-chars", type=int, default=12000)
            command.add_argument("--cursor", default="0:0")
        if name == 'next':
            command.add_argument('--query', help='A bounded v2 SearchQuery JSON; adds a justified probe to the same task queue.')
        if name == 'complete':
            command.add_argument('--restart-export',action='store_true')
            command.add_argument('--answer',required=True)
            command.add_argument('--output')
            command.add_argument('--allow-partial',action='store_true')
        if name == "submit":
            command.add_argument("--input", required=True)
        if name in ("finish", "export"):
            command.add_argument("--output", required=True)
            command.add_argument("--allow-partial", action="store_true")
            command.add_argument("--format", dest="formats", action="append", choices=("markdown", "html", "drawio", "mermaid"))
            command.add_argument('--restart-export', action='store_true')
            command.add_argument('--adopt-output', action='store_true')
    try:
        args = parser.parse_args(argv)
    except InvalidRequest as exc:
        failure("INVALID_REQUEST", str(exc), "Run mole --help.")
        return 2

    if sys.version_info < (3, 11):
        failure("PYTHON_UNSUPPORTED", "MOLE requires Python 3.11 or newer.",
                "Run this entrypoint with Python 3.11+.")
        return 3

    if args.command != "doctor":
        try:
            options = vars(args).copy()
            command = options.pop("command")
            options.pop("json")
            if command == "start":
                result = pipeline.start(**options)
            elif command == 'begin':
                from molekit.investigations import begin
                result = begin(**options)
            else:
                result = pipeline.operate(command, **options)
            emit({"protocolVersion": "1.0", "ok": True, **result})
            return 0
        except MoleError as exc:
            failure(exc.code, str(exc), exc.action)
            return exc.exit_code
        except PermissionError:
            failure("OUTPUT_PERMISSION_DENIED", "Permission denied.", "Use an accessible workspace/output.")
            return 4
        except FileNotFoundError:
            failure("FILE_MISSING", "Required file does not exist.", "Check workspace and input paths.")
            return 2
        except OSError:
            failure("IO_ERROR", "Filesystem operation failed.", "Check paths, disk space, and permissions.")
            return 4
        except Exception as exc:
            diagnostic_id = save_diagnostic(args.workspace, exc)
            failure("INTERNAL_ERROR", "Unexpected engine failure.", "Preserve the workspace and report the diagnostic ID.", diagnostic_id)
            return 10

    payload = Path(__file__).resolve().parents[1]
    required = ["SKILL.md", "LICENSE", "agents/openai.yaml", "scripts/mole.py",
                "schemas/knowledge-model.v1.schema.json", "schemas/task.v1.schema.json",
                "schemas/semantic-patch.v1.schema.json", "schemas/cli-envelope.v1.schema.json",
                "assets/explorer/explorer.js", "assets/explorer/explorer.css", "assets/explorer/overrides.js",
                "assets/explorer/template.html", "assets/explorer/blocks.js"]
    required += ["molekit/" + name + ".py" for name in
                 ("__init__", "cli", "errors", "workspace", "pipeline", "model", "scanner",
                  "adapters", "agent", "knowledge", "markdown", "html", "layout", "drawio", "mermaid", "update", "safety",
                  "python_ast", "control_flow", "flow", "snapshots", "output", "quality")]
    required += ['molekit/requests.py', 'molekit/investigations.py', 'molekit/retrieval.py', 'molekit/process_graph.py', 'molekit/planning.py', 'molekit/delivery.py', 'molekit/reuse.py', 'schemas/answer-draft.v1.schema.json',
                 'schemas/search-query.v1.schema.json', 'schemas/process-graph.v1.schema.json', 'schemas/semantic-patch.v2.schema.json',
                 'schemas/analysis-request.v2.schema.json', 'schemas/deliverable-contract.v1.schema.json',
                 'schemas/investigation-state.v2.schema.json', 'schemas/cli-envelope.v2.schema.json']
    required += ["references/" + name + ".md" for name in ("agent-protocol", "evidence-policy", "confluence-export", "ux-contract", "delivery-recipes", "process-graph")]
    if not all((payload / name).is_file() for name in required):
        failure("PAYLOAD_INCOMPLETE", "Installed skill payload is incomplete.", "Copy the entire skills/mole directory.")
        return 3
    result = {
        "protocolVersion": "1.0", "status": "READY", "nextAction": "start",
        "ok": True,
        "engineVersion": __version__,
        "supportedProtocols": ["1.0", "2.0"],
        "pythonVersion": ".".join(map(str, sys.version_info[:3])),
        "checks": {"pythonSupported": True, "bundledEngine": True, "payloadComplete": True},
        "capabilities": ["doctor", "start", "begin", "next", "inspect", "submit", "status", "check", "complete", "finish", "export", "diff", "update"],
        "limitations": ["Static analysis produces candidates; runtime behavior and semantic truth require evidence-backed review.",
                        "Python-first; other languages have reduced coverage."],
    }
    if args.json:
        emit(result)
    else:
        print("MOLE {}: runtime ready (Python {}).".format(
            __version__, result["pythonVersion"]))
        print(result["limitations"][0])
    return 0
