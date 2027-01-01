import unittest
from diagnostics import phase_example, weekly_example, battery_example, log_example


class Diagnostics(unittest.TestCase):
    def test_phase_and_coverage(self):
        r = phase_example()
        self.assertEqual((r["tramos"],r["esperados"],r["excesos_fase_tramo"]),(287,288,1))
        self.assertEqual(r["maximos_por_dia_fase"][0]["sin_wp_ni_carga_byd_w"],1600)

    def test_no_missing_as_zero(self):
        self.assertEqual(weekly_example()["valid_days"],5)
        self.assertTrue(weekly_example()["review"])

    def test_battery(self):
        self.assertEqual(battery_example()["estado"],"reposo")

    def test_duplicate_review(self):
        r = log_example()
        self.assertEqual(len(r["ultimos"]),1)
        self.assertEqual(r["totales"]["inconcluso"],1)
        self.assertEqual(r["ultimos"][0]["ultimo"],200)
