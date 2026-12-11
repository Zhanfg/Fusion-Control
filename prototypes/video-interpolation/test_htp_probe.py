#!/usr/bin/env python3
from pathlib import Path
import tempfile
import unittest

from htp_probe import CASES, execute, fixtures, generate, integer_reference, model_bytes, verify_bytes


class HtpProbe(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root=Path(d.name)

    def test_neutral_and_impulse_reference(self):
        x=bytearray([128]*128)
        self.assertEqual(integer_reference(x),bytes([121]*72))
        x[9]=131   # in_ch 0, y=1, x=1
        y=integer_reference(x)
        self.assertEqual([y[0],y[1],y[6],y[7]],[115,121,118,127])
        self.assertEqual(len(y),72)

    def test_authored_fixture_bytes_and_saturation(self):
        m=generate(self.root/"fixture")
        self.assertEqual(model_bytes(),(self.root/"fixture/probe.onnx").read_bytes())
        self.assertGreater(m["cases"]["edges"]["saturated_lo"],0)
        self.assertGreater(m["cases"]["edges"]["saturated_hi"],0)
        self.assertEqual({len(fixtures(k)) for k in CASES},{128})

    def test_modified_tensor_rejected(self):
        d=self.root/"fixture"; generate(d)
        old=(d/"edges.expected.u8").read_bytes()
        (d/"edges.expected.u8").write_bytes(bytes([old[0]^1])+old[1:])
        with self.assertRaisesRegex(ValueError,"fixture case differs"):
            verify_bytes(d)

    def test_modified_graph_rejected(self):
        d=self.root/"fixture"; generate(d)
        with (d/"probe.onnx").open("ab") as f: f.write(b"spoof")
        with self.assertRaisesRegex(ValueError,"model is not"):
            verify_bytes(d)

    def test_cpu_runtime_outputs_exact_and_does_not_claim_htp(self):
        d=self.root/"fixture"; generate(d)
        r=execute(d,self.root/"cpu","cpu")
        self.assertTrue(r["exact_numerics"],r)
        self.assertTrue(r["expected_provider_only"],r)
        self.assertEqual(r["observed_node_providers"],["CPUExecutionProvider"])
        self.assertFalse(r["pjz110_v79_hardware_verified"])
        self.assertEqual(sum(v["output_values"] for v in r["cases"].values()),144)

    def test_no_false_qnn_pass_before_runtime_or_filesystem_access(self):
        from unittest.mock import patch
        with patch("htp_probe.verify_bytes", side_effect=AssertionError("must not read fixture")):
            with self.assertRaisesRegex(ValueError, "no approved v79-capable execution provider"):
                execute(self.root/"missing",self.root/"htp","qnn-htp")
        self.assertFalse((self.root/"htp").exists())


if __name__=="__main__":
    unittest.main()
