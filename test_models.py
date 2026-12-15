import unittest,io
import pandas as pd
import numpy as np
import app as a
import smart_models as m
class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.d=a.load_data();cls.raw=pd.read_csv(io.StringIO(a.ANTIGUA_CSV))
    def test_annual_time_split(self):
        for t in m.ANNUAL_TARGETS:
            for y in range(2022,2026):
                f,b,e=m.annual_model(self.d,t,y)
                self.assertTrue((b.training_end<b.year).all()); self.assertTrue(b.year.le(y).all()); self.assertTrue(f.year.eq(y+1).all());self.assertTrue(f.prediction.ge(0).all());self.assertTrue(np.isfinite(f.prediction).all()); self.assertEqual(len(f),6)
                for _,row in b.iterrows():
                    orig=self.d[(self.d.country_iso3==row.country_iso3)&(self.d.year==row.year-1)][t].iloc[0]
                    self.assertAlmostEqual(row.baseline,orig)
                self.assertAlmostEqual(e['Ridge']['WAPE'],100*(b.actual-b.prediction).abs().sum()/b.actual.sum())
    def test_future_mutation_no_leakage(self):
        d=self.d.copy();d.loc[d.year.gt(2023),'stay_over_arrivals']*=100
        f,b,_=m.annual_model(self.d,'stay_over_arrivals',2023);ff,bb,_=m.annual_model(d,'stay_over_arrivals',2023)
        np.testing.assert_allclose(f.prediction,ff.prediction);np.testing.assert_allclose(b.prediction,bb.prediction)
    def test_monthly_time_split(self):
        f,b,e,h=m.monthly_model(self.raw);self.assertEqual(len(f),12);self.assertEqual(len(b),36);self.assertTrue((b.training_end<b.date).all());self.assertTrue(f.date.min()>h.date.max());self.assertTrue(f.prediction.ge(0).all());self.assertTrue(np.isfinite(f.prediction).all())
        for _,r in f.iterrows(): self.assertAlmostEqual(r.baseline,h.loc[h.date.eq(r.date-pd.DateOffset(years=1)),'actual'].iloc[0])
        self.assertAlmostEqual(e['Naive']['WAPE'],100*(b.actual-b.baseline).abs().sum()/b.actual.sum())
    def test_pca_scope(self):
        for y in range(2022,2026):
            p,l,r,n,py=m.market_profiles(self.d,y);self.assertEqual(len(p),6);self.assertTrue(p.year.eq(py).all());self.assertLessEqual(py,y);self.assertTrue(np.isfinite(p[['PC1','PC2']]).all().all());self.assertTrue(0<sum(r)<=1);self.assertEqual(l.shape,(5,2))
    def test_bad_target(self):
        with self.assertRaises(ValueError):m.annual_model(self.d,'sales',2025)
if __name__=='__main__':unittest.main()
