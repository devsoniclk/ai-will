import copy, json, os, tempfile, unittest
from ai_will.checklist import checklist
from ai_will.cli import TEMPLATE, main
from ai_will.spec import validate


class T(unittest.TestCase):
    def test_template_valid(self):
        self.assertEqual(validate(TEMPLATE), [])

    def test_rules(self):
        w = copy.deepcopy(TEMPLATE)
        w["assets"][0]["beneficiary"] = "nobody"
        w["assets"].append({"id": "bot", "kind": "agent", "provider": "p", "disposition": "keep-running", "beneficiary": "b1"})
        w["assets"].append({"id": "bot", "kind": "robot", "provider": "p", "disposition": "delete"})
        errs = " | ".join(validate(w))
        for frag in ["not listed", "budget_limit", "duplicate id", "kind must be"]:
            self.assertIn(frag, errs)

    def test_secret_blocked(self):
        w = copy.deepcopy(TEMPLATE)
        w["assets"][0]["notes"] = "key is sk-abcdefghijklmnopqrstuvwx"
        self.assertTrue(any("secret" in e for e in validate(w)))

    def test_checklist_order(self):
        steps = checklist(TEMPLATE)
        self.assertTrue(steps[0].startswith("Stop or pause"))
        self.assertTrue(any("give the export to Beneficiary name" in s for s in steps))
        self.assertTrue(steps[-1].startswith("[trading-agent]"))

    def test_cli(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump(TEMPLATE, fh)
        try:
            self.assertEqual(main(["validate", fh.name]), 0)
            self.assertEqual(main(["checklist", fh.name]), 0)
        finally:
            os.unlink(fh.name)


if __name__ == "__main__":
    unittest.main()
