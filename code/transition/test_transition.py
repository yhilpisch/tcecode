"""Regression checks for evidence boundaries and malformed scenario input."""
import tempfile
from pathlib import Path
import unittest
from evidence_models import planning_margin, resource_scenario
from custody_tabletop import inventory
from tls_evidence import negotiated_group


class EvidenceBoundaryTests(unittest.TestCase):
    def test_cipher_suite_does_not_establish_a_group(self):
        self.assertIsNone(negotiated_group(
            "Protocol version: TLSv1.3\nCiphersuite: TLS_AES_256_GCM_SHA384\n"))
        self.assertIsNone(negotiated_group("Offered groups: X25519MLKEM768"))
        self.assertEqual(negotiated_group(
            "Negotiated TLS1.3 group: X25519MLKEM768\n"), "X25519MLKEM768")

    def test_invalid_models_do_not_produce_forecasts(self):
        for duration in (-1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                planning_margin(10, 3, duration)
        with self.assertRaises(ValueError):
            resource_scenario(1200, 0, 100, 1e-6)
        with self.assertRaises(ValueError):
            resource_scenario(1200, 400, 100, float("nan"))

    def test_unknown_inventory_dependency_is_rejected(self):
        source = Path(__file__).with_name("custody_inventory.csv").read_text()
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "inventory.csv"
            path.write_text(source.replace(",firmware,", ",missing-device,", 1))
            with self.assertRaisesRegex(ValueError, "Unknown dependency"):
                inventory(path)


if __name__ == "__main__":
    unittest.main()
