"""Đo tra cứu theo mã ở cuối danh sách, không tính I/O hay sinh dữ liệu."""
import platform,sys,random
from timeit import repeat
from statistics import median
from bnpl import index_by_id,load

def measure():
    print(platform.python_implementation(),sys.version.split()[0],platform.machine())
    print('n,build_ms,linear_us,dict_us')
    original=load()
    for n in (100,1000,5000,10000):
        rows=[dict(original[i%5], Customer_ID=f'KH{i:06d}') for i in range(n)]
        key=rows[-1]['Customer_ID']
        idx=index_by_id(rows)
        def linear():
            for row in rows:
                if row['Customer_ID']==key:
                    return row
        assert linear() is idx[key]
        def elapsed(fn,k):
            return median(repeat(fn,number=k,repeat=7))/k
        print(f'{n},{elapsed(lambda:index_by_id(rows),5)*1000:.4f},{elapsed(linear,200)*1e6:.3f},{elapsed(lambda:idx[key],20000)*1e6:.4f}')
if __name__=='__main__':
    measure()
