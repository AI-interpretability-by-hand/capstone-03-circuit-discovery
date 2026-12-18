"""Independent checks for the reference implementation or a student submission."""
import unittest
import numpy as np
from numpy.testing import assert_allclose
try:
    import solution as lab
except ModuleNotFoundError as exc:
    if exc.name != "solution":
        raise
    import starter as lab


class Checks(unittest.TestCase):
    def test_data(self):
        x = lab.load()
        self.assertTrue(np.isfinite(x).all())
        assert_allclose(x, lab.generate(), rtol=1.e-9, atol=1.e-10)

    def test_clean_and_ambiguous(self):
        h = lab.cache([0,1,2,0])
        assert_allclose(lab.attend(h),np.array([2.,9.,1.,0.,0.,0.])/12)
        self.assertAlmostEqual(lab.ambiguous_case()["gap"],0)
        self.assertAlmostEqual(lab.ambiguous_case()["first"],9/21)

    def test_cache_isolation(self):
        r = lab.cache([3,1,2,0])
        original = {k:v.copy() for k,v in r.items()}
        d = lab.cache([0,1,2,0])
        p = lab.patch(r,d,["K1"])
        self.assertFalse(np.shares_memory(p["K"],d["K"]))
        for k in r:
            assert_allclose(r[k],original[k])
            self.assertFalse(np.shares_memory(p[k],r[k]))
        assert_allclose(p["V"],r["V"])
        assert_allclose(p["K"][1],d["K"][1])
        new = lab.patch(r,d,["V0"])
        assert_allclose(new["V"][0],d["V"][0])
        assert_allclose(new["K"],r["K"])

    def test_query_holdout(self):
        x=lab.load()
        self.assertFalse(set(x[x[:,0]==1,1]) & set(x[x[:,0]==0,1]))
        out=lab.run(x)
        self.assertEqual(out["minimal"],[["K1"]])
        self.assertEqual(out["held_out_pairs"],120)
        self.assertAlmostEqual(out["held_out"]["K1"],1.)
        self.assertAlmostEqual(out["held_out"]["V0"],0.)

    def test_no_denominator(self):
        with self.assertRaises(ValueError):
            lab.trial([0,0,1,2,0],["K1"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
