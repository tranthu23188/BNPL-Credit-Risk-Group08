"""Nhóm 8 • Tiền nhập bằng triệu đồng. Mọi phép so sánh dùng phân số chính xác."""
import csv
import re
from datetime import date
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIELDS = 'Customer_ID Monthly_Income Purchase_Amount Total_Payments Late_Payments Current_Debt Monthly_Debt_Obligation'.split()
LOW, MID, HIGH = 'Thấp', 'Trung bình', 'Cao'

def money(v):
    """Giới hạn 6 chữ số lẻ để giá trị là bội nguyên của 1 đồng."""
    s = str(v).strip().replace(',', '.')
    if not re.fullmatch(r'[0-9]{1,10}(?:\.[0-9]{1,6})?', s):
        raise ValueError('Tiền phải không âm, tối đa 10 chữ số nguyên và 6 chữ số lẻ.')
    return F(s)

def count(v):
    if not re.fullmatch('[0-9]{1,9}', str(v).strip()):
        raise ValueError('Số kỳ phải là số nguyên không âm, tối đa 9 chữ số.')
    return int(v)

def half_up(x):
    return int(x + F(1,2))  # x không âm

def fmt(x, places=2):
    if x is None:
        return '—'
    a, b = divmod(half_up(x*10**places), 10**places)
    return f'{a}.{b:0{places}d}' if places else str(a)

def customer_id(s):
    if not isinstance(s, str) or not re.fullmatch('KH[0-9]{3,9}',s.strip()):
        raise ValueError('Mã phải gồm KH và 3 đến 9 chữ số.')
    return s.strip()

def load():
    with (ROOT/'khach_hang.csv').open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def index_by_id(rows):
    idx = {}
    for r in rows:
        key = customer_id(r['Customer_ID'])
        if key in idx:
            raise ValueError('Trùng mã ' + key)
        idx[key] = r
    return idx

def classify(score, late, rate, debt_ratio):
    flags = []
    if late >= 3:
        flags.append('Từ 3 kỳ trễ')
    if rate >= F(2,5):
        flags.append('Tỷ lệ trễ ≥ 40%')
    if debt_ratio > F(2,5):
        flags.append('Dư nợ/thu nhập > 40%')
    if flags:
        return HIGH, ', '.join(flags)
    if score < 55:
        return HIGH, 'Điểm dưới 55'
    if score >= 75 and late == 0:
        return LOW, 'Từ 75 điểm, không trễ'
    return MID, 'Đã trả trễ dù đạt từ 75 điểm' if score >= 75 else 'Từ 55 đến 74 điểm'

def evaluate(r, overdue=None):
    """overdue là phần gốc đang quá hạn, tính bằng triệu đồng. None = chưa đối soát."""
    try:
        key = customer_id(r['Customer_ID'])
        inc, purchase, debt = (money(r[k]) for k in (FIELDS[1],FIELDS[2],FIELDS[5]))
        n, late = (count(r[k]) for k in FIELDS[3:5])
        due = r.get(FIELDS[6])
        due = None if due in (None, '') else money(due)
        if inc <= 0 or purchase <= 0:
            raise ValueError('Thu nhập và giá trị đơn phải dương.')
        if late > n:
            raise ValueError('Số kỳ trễ vượt tổng số kỳ đã thanh toán.')
        if overdue is not None:
            overdue = money(overdue)
            if overdue > debt:
                raise ValueError('Quá hạn vượt dư nợ.')
    except (ValueError,KeyError,TypeError) as err:
        return dict(Status='INVALID_DATA', Reason=str(err))
    ratio, order = debt/inc, purchase/inc
    result = dict(Customer_ID=key, DTI=fmt(100*due/inc) if due is not None else None,
                  Debt_Ratio=fmt(100*ratio), Debt_Level='Vượt 40%' if ratio>F(2,5) else 'Không vượt 40%')
    if not n:
        return dict(result, Status='REVIEW', Reason='Chưa có kỳ đã trả. Cần rà soát lịch sử.')
    rate = F(late,n)
    parts = [40*max(0,1-F(3,2)*rate), 30*max(0,1-2*ratio),
             15*max(0,1-F(5,3)*order), 15*min(1,inc/20)]
    score = half_up(sum(parts))
    tier, reason = classify(score,late,rate,ratio)
    base = inc * {LOW:F(1,2), MID:F(1,4), HIGH:0}[tier] * F(700+3*score,1000)
    available = max(0,base-debt)
    if overdue:
        available = 0
        reason += '. Tạm khóa do còn quá hạn'
    action = ('Tạm khóa' if overdue else 'Không cấp mới' if not available else
              'Vượt hạn mức' if purchase > available else 'Trong hạn mức')
    return dict(result, Status='OK', Payment_Rate=fmt(100*(1-rate)),
                Late_Payment_Rate=fmt(100*rate), Components=[fmt(p,4) for p in parts],
                Raw_Score=fmt(sum(parts),4), Credit_Score=score, Risk_Tier=tier,
                Base_Limit=fmt(base,6), Available_Limit=fmt(available,6),
                Check=action, Reason=reason, Reconciled=overdue is not None)

def reconcile(orders, day):
    """Một danh sách đơn của một người. Mỗi kỳ có nhiều biên nhận. Tiền là đồng nguyên."""
    cutoff = date.fromisoformat(day)
    seen = set()
    debt = past_due = completed = late = opened = 0
    for order in orders:
        oid = order['id']
        if not isinstance(oid,str) or not oid.strip() or oid in seen or not order['terms']:
            raise ValueError('Đơn thiếu mã, bị trùng hoặc thiếu lịch trả.')
        seen.add(oid)
        previous = None
        balance = 0
        for due, amount, payments in order['terms']:
            deadline = date.fromisoformat(due)
            if type(amount) is not int or amount <= 0 or (previous and deadline <= previous):
                raise ValueError('Sai số tiền hoặc thứ tự ngày đến hạn.')
            previous = deadline
            paid = total = 0
            last = None
            for stamp,value in payments:
                d = date.fromisoformat(stamp)
                if type(value) is not int or value <= 0:
                    raise ValueError('Sai biên nhận.')
                total += value
                if d <= cutoff:
                    paid += value
                    last = max(last or d,d)
            if total > amount:
                raise ValueError('Thu vượt số tiền của kỳ.')
            balance += amount-paid
            if paid == amount:
                completed += 1
                late += int(last > deadline)
            elif deadline < cutoff:
                past_due += amount-paid
        opened += int(balance>0)
        debt += balance
    return dict(debt=debt, overdue=past_due, completed=completed, late=late, opened=opened)

def from_orders(key,income,purchase,orders,day,other_debt='0'):
    book = reconcile(orders,day)
    row = dict(zip(FIELDS,[key,income,purchase,book['completed'],book['late'],
                           fmt(money(other_debt)+F(book['debt'],10**6),6)]))
    return book, evaluate(row,fmt(F(book['overdue'],10**6),6))

def batch(rows):
    # Lỗi trên một hàng không được làm mất kết quả các hàng khác.
    results = []
    used = set()
    for r in rows:
        answer = evaluate(r)
        key = answer.get('Customer_ID')
        if key is not None:
            if key in used:
                answer = dict(Status='INVALID_DATA', Reason='Trùng mã '+key)
            else:
                used.add(key)
        results.append(answer)
    return results

if __name__ == '__main__':
    import json
    print(json.dumps(batch(load()),ensure_ascii=False,indent=2))
