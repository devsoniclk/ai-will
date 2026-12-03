from __future__ import annotations
import argparse, json, sys
from . import __version__
from .checklist import checklist
from .spec import validate

TEMPLATE = {
    "spec": "ai-will/0.1", "testator": "Your name", "executor": "Executor name and how to reach them",
    "signed": "YYYY-MM-DD",
    "beneficiaries": [{"id": "b1", "name": "Beneficiary name"}],
    "assets": [
        {"id": "assistant-memory", "kind": "memory", "provider": "Your AI assistant", "disposition": "export-then-delete",
         "beneficiary": "b1", "access_hint": "Password manager entry 'AI assistant'", "notes": "Export only, do not keep using it."},
        {"id": "trading-agent", "kind": "agent", "provider": "Your agent host", "disposition": "delete",
         "description": "the automated agent and its API keys"},
    ],
}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="ai-will", description="Write, check and execute a will for AI assets.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init", help="print a starter will")
    v = sub.add_parser("validate", help="check a will for problems"); v.add_argument("file")
    c = sub.add_parser("checklist", help="print the executor's checklist"); c.add_argument("file")
    c.add_argument("--format", choices=["text", "markdown"], default="text")
    ap.add_argument("--version", action="version", version=__version__)
    a = ap.parse_args(argv)
    if a.cmd == "init":
        print(json.dumps(TEMPLATE, indent=2)); return 0
    will = json.load(open(a.file))
    errs = validate(will)
    if a.cmd == "validate" or errs:
        for e in errs:
            print(f"problem: {e}", file=sys.stderr)
        if a.cmd == "validate":
            print(f"{len(will.get('assets', []))} assets, {len(errs)} problems")
        return 1 if errs else 0
    steps = checklist(will)
    for i, s in enumerate(steps, 1):
        print(f"- [ ] {s}" if a.format == "markdown" else f"{i:2d}. {s}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
