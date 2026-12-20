# ai-will

**A will for your AI: memories, agents, accounts and models.**

People now leave behind assistants that remember them, agents that can spend money, fine-tuned models and voice clones. Ordinary wills do not say what happens to any of it. `ai-will` is a plain JSON format and a CLI that checks the will and turns it into a step by step checklist for the executor.

```bash
pip install git+https://github.com/devsoniclk/ai-will
ai-will init > my-ai-will.json
ai-will validate my-ai-will.json
ai-will checklist my-ai-will.json --format markdown
```

Each asset gets one disposition: delete, export-then-delete, transfer, archive, keep-running (needs a budget limit) or memorialize. The checklist always starts by pausing any agent that can act or spend in the person's name.

**No secrets in the will.** The validator rejects anything that looks like an API key, token or password; point to a password manager entry instead.

This is a planning tool, not legal advice. Check how your jurisdiction treats digital assets and include the file by reference in a proper will. MIT licensed, no dependencies.

## Tests

```bash
python3 -m unittest discover -s tests
```
