"""Compare generated results with archived baselines after running the four model scripts."""
import csv
import math
from pathlib import Path
import unittest

MODELS = Path(__file__).resolve().parents[1]


def read(name, archived=False):
    path = MODELS / ('results' if archived else '.') / name
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


class Regression(unittest.TestCase):
    def compare(self, name, keys, count):
        old, new = read(name, True), read(name)
        def index(rows):
            def key(row):
                return tuple(row[k] if k == 'scenario' else float(row[k]) for k in keys)
            result = {key(row): row for row in rows}
            self.assertEqual(len(rows), len(result))
            return result
        a, b = index(old), index(new)
        self.assertEqual(len(a), count)
        self.assertEqual(a.keys(), b.keys())
        for key, row in a.items():
            self.assertEqual(row.keys(), b[key].keys())
            for field, value in row.items():
                with self.subTest(case=key, field=field):
                    other = b[key][field]
                    try:
                        x, y = float(value), float(other)
                    except ValueError:
                        self.assertEqual(value, other)
                    else:
                        self.assertTrue(math.isfinite(x) and math.isfinite(y))
                        self.assertLessEqual(abs(x-y), max(1e-6, .002*abs(x)))

    def test_l05(self):
        self.compare('l05_best.csv', ('source_R_K_W','bank','modules','load_ratio'), 12)

    def test_prior_transient(self):
        self.compare('rocket_chp_transient_summary.csv', ('scenario','outside_C'), 9)

    def test_l06(self):
        self.compare('l06_transient.csv', ('modules','source_R','bank','ratio','outside_C','step_s'), 36)
        rows = read('l06_transient.csv')
        expected = {(r,n,b,m) for r,ns in ((.14,(4,8,12)),(.06,(8,14,20)))
                    for n in ns for b in (1,2,4) for m in (1.,1.5)}
        self.assertEqual(expected, {tuple(float(row[k]) for k in ('source_R','modules','bank','ratio')) for row in rows})
        for row in rows:
            self.assertAlmostEqual(float(row['fuel_kWh']), 97.69035672773708, places=6)
            self.assertEqual(float(row['outside_C']), 0.)
            self.assertEqual(float(row['step_s']), 120.)
            self.assertLess(float(row['energy_residual_W']), 1e-5)
            self.assertLess(float(row['cycle_drift_K']), .02)
            self.assertEqual(row['screen_pass'], 'True')
            self.assertLessEqual(float(row['peak_input_W']), 1000.)
            self.assertLessEqual(float(row['peak_supply_C']), 80.)

if __name__ == '__main__':
    unittest.main()
