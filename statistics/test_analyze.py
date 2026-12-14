import csv
import tempfile
import unittest
from pathlib import Path
from analyze import wilson, compare, sample_size, load_cohort, segment, summarize_counts

class TestStats(unittest.TestCase):
    def test_wilson(self):
        lo,hi=wilson(50,100)
        self.assertAlmostEqual(lo,.40383,places=4)
        self.assertAlmostEqual(hi,.59617,places=4)
    def test_boundary(self):
        self.assertAlmostEqual(wilson(0,100)[0],0)
        self.assertAlmostEqual(wilson(100,100)[1],1)
    def test_equal_rates(self):
        self.assertEqual(compare(50,100,50,100)['p_value'],1)
    def test_difference(self):
        x=compare(194,1426,649,1983)
        self.assertLess(x['ci95'][1],0)
        self.assertLess(x['p_value'],1e-20)
    def test_power(self):
        self.assertGreater(sample_size(.136,.02),sample_size(.136,.03))
        self.assertGreater(sample_size(.136,.03,power=.9),sample_size(.136,.03))
    def test_cohort_and_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'events.csv'
            rows=[['1','a','page_view','2026-01-01 00:00:00','social'],['2','a','add_to_cart','2026-01-01 01:00:00','social'],['2','a','add_to_cart','2026-01-01 01:00:00','social'],['3','a','purchase','2026-01-02 01:00:00','social'],['4','b','page_view','2026-01-02 02:00:00','organic']]
            with path.open('w',newline='') as f:
                w=csv.writer(f);w.writerow(['event_id','user_id','event_type','event_date','traffic_source']);w.writerows(rows)
            cohort,audit=load_cohort(path)
            self.assertEqual(audit['unique_events'],4)
            self.assertEqual(audit['immature'],1)
            self.assertEqual((cohort[0]['cart'],cohort[0]['buy']),(1,0))
            self.assertEqual(segment(cohort),{'unknown':1})
            h=Path(tmp)/'history.csv';h.write_text('user_id,purchase_date\na,2025-12-31\n')
            self.assertEqual(segment(cohort,h)['returning_customer']['n'],1)
    def test_repository_aggregates(self):
        groups={'social':{'n':1426,'cart':194,'buy':98},'organic':{'n':1983,'cart':649,'buy':332},'paid_ads':{'n':944,'cart':345,'buy':199},'email':{'n':504,'cart':315,'buy':170}}
        x=summarize_counts(groups)
        self.assertEqual(sum(c['n'] for c in x['channels'].values()),4857)
        self.assertAlmostEqual(x['channels']['social']['cart_rate'],194/1426)

if __name__=='__main__': unittest.main()
