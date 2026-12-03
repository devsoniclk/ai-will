"""AI will format (v0.1).

Lists each AI asset a person leaves behind (assistant memories, agents, API
accounts, fine-tuned models, chat histories) and what should happen to it.
It holds instructions, never secrets: credentials stay in a password manager
and the will only says where an executor should look."""
from __future__ import annotations
import re
from typing import List

KINDS = ["memory", "chat-history", "agent", "api-account", "model", "dataset", "voice-clone", "avatar", "other"]
DISPOSITIONS = ["delete", "export-then-delete", "transfer", "archive", "keep-running", "memorialize"]
NEEDS_BENEFICIARY = {"transfer", "export-then-delete", "keep-running"}
SECRET = re.compile(r"(sk-[A-Za-z0-9_\-]{16,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|xox[abp]-[A-Za-z0-9\-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|(?:password|passwd|api[_-]?key|secret|token)\s*[:=]\s*\S{6,})", re.I)


def _strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from _strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from _strings(v)


def validate(will) -> List[str]:
    errs = []
    if not isinstance(will, dict):
        return ["will must be an object"]
    if will.get("spec") != "ai-will/0.1":
        errs.append("spec must be 'ai-will/0.1'")
    for k in ("testator", "executor", "assets"):
        if not will.get(k):
            errs.append(f"missing {k}")
    people = {p.get("id") for p in will.get("beneficiaries", []) if isinstance(p, dict)}
    seen = set()
    for i, a in enumerate(will.get("assets", []) or []):
        tag = f"asset {i} ({a.get('id', '?')})" if isinstance(a, dict) else f"asset {i}"
        if not isinstance(a, dict):
            errs.append(f"{tag}: must be an object"); continue
        for k in ("id", "kind", "provider", "disposition"):
            if not a.get(k):
                errs.append(f"{tag}: missing {k}")
        if a.get("id") in seen:
            errs.append(f"{tag}: duplicate id")
        seen.add(a.get("id"))
        if a.get("kind") and a["kind"] not in KINDS:
            errs.append(f"{tag}: kind must be one of {KINDS}")
        d = a.get("disposition")
        if d and d not in DISPOSITIONS:
            errs.append(f"{tag}: disposition must be one of {DISPOSITIONS}")
        if d in NEEDS_BENEFICIARY:
            b = a.get("beneficiary")
            if not b:
                errs.append(f"{tag}: disposition '{d}' needs a beneficiary")
            elif b not in people:
                errs.append(f"{tag}: beneficiary '{b}' is not listed in beneficiaries")
        if d == "keep-running" and not a.get("budget_limit"):
            errs.append(f"{tag}: keep-running needs a budget_limit so costs cannot run forever")
    for s in _strings(will):
        if SECRET.search(s):
            errs.append("contains what looks like a secret; store credentials in a password manager and reference it instead")
            break
    return errs
