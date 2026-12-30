import json, unittest
from copy import deepcopy
from bnpl import (ROOT, load, evaluate, batch, reconcile, classify, index_by_id,
                  from_orders, F, LOW, MID, HIGH)

class Rules(unittest.TestCase):
    def setUp(self):
        self.rows=load()
        self.plan=json.loads((ROOT/'lich_tra.json').read_text(encoding='utf8'))
    def result(self,**kwargs):
        return evaluate({**self.rows[0],**kwargs})
    def test_01_scores(self):
        self.assertEqual([x['Credit_Score'] for x in batch(self.rows)],[87,26,78,85,22])
    def test_02_tiers(self):
        self.assertEqual([x['Risk_Tier'] for x in batch(self.rows)],[LOW,HIGH,MID,LOW,HIGH])
    def test_03_limits(self):
        self.assertEqual([x['Available_Limit'] for x in batch(self.rows)],
                         ['6.207500','0.000000','2.670000','4.275000','0.000000'])
    def test_04_half_up(self):
        r=evaluate(self.rows[3])
        self.assertEqual((r['Raw_Score'],r['Credit_Score']),('84.5000',85))
    def test_05_zero_income(self):
        self.assertEqual(self.result(Monthly_Income=0)['Status'],'INVALID_DATA')
    def test_06_bad_history(self):
        self.assertEqual(self.result(Late_Payments=7)['Status'],'INVALID_DATA')
    def test_07_negative(self):
        self.assertEqual(self.result(Current_Debt=-1)['Status'],'INVALID_DATA')
    def test_08_count(self):
        for n in (0.5,True,'NaN',-1):
            self.assertEqual(self.result(Total_Payments=n)['Status'],'INVALID_DATA')
    def test_09_empty_history(self):
        r=self.result(Total_Payments=0)
        self.assertTrue(r['Status']=='REVIEW' and 'Credit_Score' not in r)
    def test_10_all_late(self):
        self.assertEqual(self.result(Late_Payments=6)['Risk_Tier'],HIGH)
    def test_11_boundary_debt(self):
        self.assertEqual(self.result(Current_Debt=6)['Risk_Tier'],MID)
        self.assertEqual(self.result(Current_Debt='6.000001')['Risk_Tier'],HIGH)
    def test_12_boundary_late(self):
        self.assertEqual(classify(76,2,F(2,5),0)[0],HIGH)
    def test_13_three_late(self):
        self.assertEqual(classify(90,3,F(3,100),0)[0],HIGH)
    def test_14_two_late(self):
        self.assertEqual(classify(90,2,F(2,100),0)[0],MID)
    def test_15_thresholds(self):
        self.assertEqual([classify(s,0,0,0)[0] for s in (54,55,74,75)],[HIGH,MID,MID,LOW])
    def test_16_missing_dti(self):
        self.assertIsNone(self.result()['DTI'])
    def test_17_dti(self):
        r=self.result(Monthly_Debt_Obligation='0,75')
        self.assertEqual((r['DTI'],r['Debt_Ratio']),('5.00','6.67'))
    def test_18_no_mutation(self):
        before=deepcopy(self.rows)
        batch(self.rows)
        self.assertEqual(self.rows,before)
    def test_19_duplicate(self):
        rows=self.rows+self.rows[:1]
        self.assertRaises(ValueError,index_by_id,rows)
        self.assertEqual(batch(rows)[-1]['Status'],'INVALID_DATA')
    def test_20_dates(self):
        a,b=[reconcile(self.plan[k],'2026-03-31') for k in ('An','Bình')]
        self.assertEqual((a['debt'],b['debt'],a['overdue'],b['overdue']),(1200000,1200000,600000,0))
    def test_21_cure(self):
        a=reconcile(self.plan['An'],'2026-04-02')
        self.assertEqual((a['debt'],a['overdue'],a['late']),(600000,0,2))
    def test_22_partial(self):
        case=[dict(id='X',terms=[['2026-03-31',100,[['2026-03-31',40]]]])]
        self.assertEqual(reconcile(case,'2026-03-31')['overdue'],0)
        self.assertEqual(reconcile(case,'2026-04-01')['overdue'],60)
    def test_23_multi(self):
        b,r=from_orders('KH101','12','2',self.plan['An']+self.plan['Bình'],'2026-03-31')
        self.assertEqual((b['opened'],b['debt'],r['Check']),(2,2400000,'Tạm khóa'))
    def test_24_excess(self):
        self.assertRaises(ValueError,reconcile,[dict(id='X',terms=[['2026-03-31',100,[['2026-03-31',101]]]])],'2026-04-01')
    def test_25_invalid_money(self):
        for v in ['1.0000009','1/2','NaN','Infinity','',False]:
            self.assertEqual(self.result(Monthly_Income=v)['Status'],'INVALID_DATA')
    def test_26_order(self):
        self.assertEqual(evaluate(self.rows[2])['Check'],'Vượt hạn mức')
    def test_27_floor(self):
        r=self.result(Monthly_Income=20,Purchase_Amount=1,Current_Debt=8,Late_Payments=1)
        self.assertEqual((r['Risk_Tier'],r['Available_Limit']),(MID,'0.000000'))
    def test_28_invalid_dates(self):
        self.assertRaises(ValueError,reconcile,self.plan['An'],'2026-02-30')
    def test_29_overdue_block(self):
        r=evaluate(self.rows[0],overdue='0.1')
        self.assertEqual((r['Risk_Tier'],r['Available_Limit']),(LOW,'0.000000'))
    def test_30_bad_id(self):
        self.assertEqual(self.result(Customer_ID=' ')['Status'],'INVALID_DATA')

if __name__=='__main__':
    unittest.main(verbosity=2)
