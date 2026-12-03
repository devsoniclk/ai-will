"""Turn a will into an ordered checklist for the executor."""
from __future__ import annotations
from typing import List

STEPS = {
    "delete": ["Sign in to {provider} using {access}", "Delete {what}", "Request written confirmation of deletion from {provider}"],
    "export-then-delete": ["Sign in to {provider} using {access}", "Export {what} and give the export to {beneficiary}", "Delete {what}", "Request written confirmation of deletion from {provider}"],
    "transfer": ["Contact {provider} about transferring {what} to {beneficiary}", "If transfer is not offered, export {what} and give it to {beneficiary}, then close the original"],
    "archive": ["Sign in to {provider} using {access}", "Export {what} to the archive location: {archive}", "Close or disable the account"],
    "keep-running": ["Hand control of {what} to {beneficiary}", "Set a spending cap of {budget_limit} at {provider}", "Review on {review}; stop if no longer wanted"],
    "memorialize": ["Ask {provider} whether a memorial or read-only mode exists for {what}", "If not, archive then delete"],
}
ORDER = ["keep-running", "transfer", "export-then-delete", "archive", "memorialize", "delete"]


def checklist(will) -> List[str]:
    names = {p["id"]: p.get("name", p["id"]) for p in will.get("beneficiaries", [])}
    out = []
    first = ["Stop or pause any agent that can spend money or act in the testator's name"]
    if any(a.get("kind") == "agent" for a in will["assets"]):
        out += first
    for a in sorted(will["assets"], key=lambda a: ORDER.index(a["disposition"])):
        ctx = {
            "provider": a["provider"], "what": a.get("description") or f"{a['kind']} '{a['id']}'",
            "access": a.get("access_hint", "the credentials referenced in the password manager"),
            "beneficiary": names.get(a.get("beneficiary"), a.get("beneficiary", "")),
            "archive": a.get("archive_location", "the location named by the testator"),
            "budget_limit": a.get("budget_limit", ""), "review": a.get("review_date", "a date set by the executor"),
        }
        for s in STEPS[a["disposition"]]:
            out.append(f"[{a['id']}] " + s.format(**ctx))
        if a.get("notes"):
            out.append(f"[{a['id']}] Note from testator: {a['notes']}")
    return out
