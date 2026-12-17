import json
import unittest
from bench import grade, TARGET, HASH


class Pilot(unittest.TestCase):
    def test_reference(self):
        self.assertEqual(HASH, "7823860b182374c138ed990ce727377330515471eac1dbf99a77a1abe91bbf56")
        for v in (TARGET["lo"],TARGET["hi"]):
            self.assertLess(abs((3*v-1)**2-3.6*v**3),1e-12)
        rounded = {k: round(v,5) for k,v in TARGET.items()}
        self.assertEqual(grade(json.dumps(rounded),"stop")["problems"],4)
        rounded["lo"] = 0.60340
        self.assertEqual(grade(json.dumps(rounded),"stop")["problems"],3)

    def test_failures(self):
        self.assertEqual(grade("", "length")["status"],"truncated")
        for bad in ("{}", "[]", "n/a", json.dumps(dict(TARGET,Q=True)),
                    json.dumps(dict(TARGET,L=float("nan"))),
                    '{"R":0,' + json.dumps(TARGET)[1:]):
            self.assertEqual(grade(bad,"stop")["status"],"invalid_format")

class Audit(unittest.TestCase):
    def test_domain(self):
        from audit import audit
        reply = json.dumps(dict(TARGET,lo=.25289))
        row = dict(model="control",digest="test",version="test",eval_count=1,
                   options=dict(seed=17,num_predict=2048),prompt_sha256=HASH,
                   response=reply,done_reason="stop",grade=grade(reply,"stop"))
        self.assertIn("domain_or_branch",audit(row)[-1])
        row["grade"] = {}
        with self.assertRaises(ValueError):
            audit(row)
