import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import verify_htp_capture as verifier


class CaptureTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)
        claims = (
            "scope=unattested HTP candidate capture\nmodel=PJZ110\nsoc=SM8750\n"
            "requested_htp_arch=79\nort=1.30.0\ncpu_fallback=disabled\n"
            "requires_external_trace_review=true\n"
        )
        (self.path / "capture.txt").write_text(claims, encoding="utf-8")
        self.samples = {"texture.observed.u8": b"T" * 72, "edges.observed.u8": b"E" * 72}
        for name, data in self.samples.items():
            (self.path / name).write_bytes(data)
        self.pin_patch = patch.object(verifier, "OUTPUTS",
                                      {name: verifier.sha(data) for name, data in self.samples.items()})
        self.pin_patch.start()
        self.addCleanup(self.pin_patch.stop)
        self.events = []
        for start in (100, 200):
            self.events.extend([
                {"pid": 10, "tid": 11, "ts": start, "dur": 30, "cat": "Node",
                 "name": "qnn_graph_kernel_time", "args": {"provider": verifier.QNN}},
                {"pid": 10, "tid": 11, "ts": start + 4, "dur": 15, "cat": "Kernel",
                 "name": "QNN execute", "args": {"qnn_operation": "execute",
                 "qnn_timing_source": "BACKEND", "qnn_event_type": "EXECUTE", "level": "ROOT",
                 "parent_ort_node": "qnn_graph_kernel_time"}},
            ])
        self.trace()
        (self.path / "qnn-profile.csv").write_text(
            ",".join(verifier.CSV_FIELDS) + "\n104,EXECUTE,15,us,BACKEND,ROOT,graph\n"
            "204,EXECUTE,15,us,BACKEND,ROOT,graph\n",
            encoding="utf-8",
        )

    def trace(self):
        (self.path / "ort-profile-review.json").write_text(json.dumps(self.events), encoding="utf-8")

    def test_positive_never_attests_device(self):
        result = verifier.check(self.path)
        self.assertEqual(result["paired_ort_dispatch_count"], 2)
        self.assertFalse(result["device_attestation"])

    def test_cpu_fallback_is_rejected(self):
        self.events[0]["args"]["provider"] = "CPUExecutionProvider"
        self.trace()
        with self.assertRaisesRegex(ValueError, "Non-QNN"):
            verifier.check(self.path)

    def test_setup_or_host_events_cannot_count(self):
        self.events[1]["args"]["qnn_operation"] = "finalize"
        self.events[3]["args"]["qnn_timing_source"] = "HOST"
        self.trace()
        with self.assertRaisesRegex(ValueError, "Missing distinct"):
            verifier.check(self.path)

    def test_unrelated_backend_parent_is_rejected(self):
        self.events[3]["args"]["parent_ort_node"] = "unrelated_kernel_time"
        self.trace()
        with self.assertRaisesRegex(ValueError, "Missing distinct"):
            verifier.check(self.path)

    def test_duplicate_timestamp_cannot_count_twice(self):
        self.events[3]["ts"] = self.events[1]["ts"]
        self.trace()
        with self.assertRaisesRegex(ValueError, "Missing distinct"):
            verifier.check(self.path)

    def test_changed_observed_bytes_are_rejected(self):
        (self.path / "edges.observed.u8").write_bytes(b"X" * 72)
        with self.assertRaisesRegex(ValueError, "fixture output"):
            verifier.check(self.path)

    def test_csv_only_initialization_is_rejected(self):
        (self.path / "qnn-profile.csv").write_text(
            ",".join(verifier.CSV_FIELDS) + "\n104,FINALIZE,15,us,BACKEND,ROOT,graph\n",
            encoding="utf-8",
        )
        with self.assertRaisesRegex(ValueError, "CSV lacks"):
            verifier.check(self.path)

    def test_symlink_capture_member_is_rejected(self):
        path = self.path / "edges.observed.u8"
        path.rename(self.path / "original")
        path.symlink_to("original")
        with self.assertRaisesRegex(ValueError, "regular capture"):
            verifier.check(self.path)


if __name__ == "__main__":
    unittest.main()
