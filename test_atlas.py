"""Calculation regression and evidence validation; run python -m unittest test_atlas."""
import unittest
import numpy as np
import pandas as pd
import app as a
class AtlasTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.d=a.load_data()
    def test_source_grain(self):
        self.assertEqual(len(self.d),66); self.assertEqual(self.d.duplicated(['country_iso3','year']).sum(),0)
        self.assertEqual(self.d.cruise_passenger_arrivals.isna().sum(),1)
    def test_survey(self):
        s=a.survey_data(); self.assertTrue(pd.isna(s.loc['ATG','purchase'])); self.assertEqual(s.purchase.count(),5)
        self.assertAlmostEqual(s.loc['KNA','purchase'],58.9); self.assertEqual(s.loc['VCT','cash_delivery'],40.8)
    def test_32_strategy_year_normalization_combinations(self):
        for year in range(2022,2026):
            for obj,w in a.NEW_PRESETS.items():
                for method in ['Min–max','Percentile rank']:
                    with self.subTest(year=year,obj=obj,method=method):
                        f=a.features(self.d,year); r,c,ww=a.score_markets(f,w,method)
                        self.assertEqual(len(r),6); self.assertTrue(r.score.between(0,100).all()); self.assertAlmostEqual(ww.sum(),1)
                        np.testing.assert_allclose(r.score,c.sum(axis=1).loc[r.index]);self.assertEqual(r['rank'].min(),1)
    def test_cruise_objective_corrected(self):
        w=a.NEW_PRESETS['Cruise experiences']; self.assertEqual(w[list(a.NEW_CRITERIA).index('recovery')],0);self.assertGreater(w[-1],0)
        r,_,_=a.score_markets(a.features(self.d,2025),w);self.assertEqual(r.index[0],'KNA')
    def test_tourism_excludes_resident_proxies(self):
        for n in ['Stay-over experiences','Cruise experiences']: self.assertEqual(sum(a.NEW_PRESETS[n][:3]),0)
    def test_invalid_weights(self):
        f=a.features(self.d,2025)
        for w in [[0]*7,[-1]+[1]*6,[float('nan')]+[1]*6,[1]*6]:
            with self.assertRaises(ValueError): a.score_markets(f,w)
    def test_missing_only_active(self):
        f=a.features(self.d,2025);f['cruise']=np.nan
        a.score_markets(f,a.NEW_PRESETS['Domestic ticketing'])
        with self.assertRaises(ValueError):a.score_markets(f,a.NEW_PRESETS['Cruise experiences'])
    def test_constant(self):
        f=a.features(self.d,2025);f['stay']=5
        for method in ['Min–max','Percentile rank']:
            r,_,_=a.score_markets(f,[0,0,0,1,0,0,0],method);self.assertTrue(r.score.eq(50).all());self.assertTrue(r['rank'].eq(1).all())
    def test_robustness(self):
        for w in a.NEW_PRESETS.values():
            s,d=a.robustness(a.features(self.d,2025),w);self.assertEqual(len(d)%6,0);self.assertTrue(s.scenarios.eq(d.scenario.nunique()).all());self.assertIn('Alternative normalization',d.scenario.values)
    def test_five_market_test(self):
        t=a.digital_comparison(self.d);self.assertEqual(len(t),5);self.assertNotIn('ATG',t.index);self.assertEqual(t.loc['KNA','access_rank'],5);self.assertEqual(t.loc['KNA','purchase_rank'],2)
    def test_gates(self):
        self.assertEqual(a.gate_status({}),'Commercial due diligence required');r={k:{'status':'Validated','evidence':''} for k in a.GATES};self.assertEqual(a.gate_status(r),'Commercial due diligence required');r={k:{'status':'Validated','evidence':'User-entered source'} for k in a.GATES};self.assertIn('management review',a.gate_status(r));r[next(iter(r))]['status']='Blocker';self.assertIn('blockers',a.gate_status(r))
    def test_brief(self):
        f=a.features(self.d,2025);w=a.NEW_PRESETS['Balanced expansion'];r,_,_=a.score_markets(f,w);b=a.make_brief(f,r,'ATG','Balanced expansion',{},w,'Min–max');self.assertIn('Not available',b);self.assertNotIn('Not available%',b);self.assertIn('Commercial due diligence required',b)
    def test_partial_source_records(self):
        import io
        p=pd.read_csv(io.StringIO(a.PROVIDERS_CSV));e=pd.read_csv(io.StringIO(a.EXPERIENCES_CSV));self.assertEqual(len(p),54);self.assertEqual(len(e),13);self.assertEqual(set(p.country_iso3),{'DMA','VCT'});self.assertEqual(set(e.country_iso3),{'VCT'})
    def test_seasonality(self): self.assertEqual(len(a.seasonality()),24)
if __name__=='__main__':unittest.main()
