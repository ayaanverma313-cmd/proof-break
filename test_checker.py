import unittest

from checker import EXAMPLE, inspect_chain


class WitnessTests(unittest.TestCase):
    def test_false_proof_stops_at_cancellation(self):
        result = inspect_chain(EXAMPLE)
        self.assertEqual(result["line"], 5)
        self.assertEqual(result["assignment"], {"a": 1, "b": 1})
        trace = result["trace"]
        self.assertEqual(len(trace), 5)
        for row in trace[:-1]:
            self.assertEqual(row["Left"], row["Right"])
        self.assertEqual(trace[-1], {
            "Line": 5, "Equation": "a+b = b", "Left": "2", "Right": "1",
        })

    def test_replays_later_grid_point_with_exact_fractions(self):
        result = inspect_chain("x = 2\nx/3 = 2/3\nx/3 = 1")
        self.assertEqual(result["trace"][1]["Left"], "2/3")
        self.assertEqual(result["trace"][2]["Left"], "2/3")

    def test_undefined_side_keeps_other_value(self):
        row = inspect_chain("x = 0\n1/x = x")["trace"][-1]
        self.assertEqual(row["Left"], "undefined")
        self.assertEqual(row["Right"], "0")

    def test_constants_need_no_assignment(self):
        result = inspect_chain("1 = 1\n2 = 1")
        self.assertEqual(result["assignment"], {})
        self.assertEqual(result["trace"][-1]["Left"], "2")

    def test_inconclusive_results_have_no_witness(self):
        for chain in ("x = 8\nx = 1", "x = 1\nx*x = x"):
            result = inspect_chain(chain)
            self.assertEqual(result["status"], "inconclusive")
            self.assertNotIn("trace", result)
