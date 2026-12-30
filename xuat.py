"""Xuất kết quả mô phỏng mẫu bằng lệnh python xuat.py."""
import csv
from bnpl import ROOT,load,batch,FIELDS
def export():
    rows=load()
    results=batch(rows)
    columns=FIELDS+'Status Payment_Rate Late_Payment_Rate Debt_Ratio DTI Credit_Score Risk_Tier Base_Limit Available_Limit Check Reason'.split()
    with (ROOT/'ket_qua.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,columns,extrasaction='ignore')
        w.writeheader()
        for row,r in zip(rows,results):
            w.writerow({**row,**r})
            print(r.get('Customer_ID','?'),r.get('Credit_Score','—'),r.get('Risk_Tier','—'),r.get('Available_Limit','—'),r['Reason'])
if __name__=='__main__':
    export()
