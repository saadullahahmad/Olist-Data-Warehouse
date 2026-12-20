"""Restore the split Olist source files and SQLite export, without downloads."""
from pathlib import Path
import hashlib, lzma
root=Path(__file__).resolve().parent
raw=root/'Module1/raw'
def write(path,data,expected):
    if hashlib.sha256(data).hexdigest()!=expected:
        raise ValueError('Damaged data for '+path.name)
    if path.exists() and path.read_bytes()!=data:
        raise FileExistsError('Preserving changed file '+str(path))
    if not path.exists():
        path.write_bytes(data)
    print('Verified',path.name)
for name,digest in [('olist_order_items_dataset.csv','0bc4d068c4fe38cbb01bd90e8746e3c613fe7b4baef75fab7b0e329701c3e279'),('olist_orders_dataset.csv','8df58ef3d2d7e9944010f7beecd9b75367f5588ec6e3c91cec19ae3345ef9ecf')]:
    write(raw/name,b''.join((raw/(name+part)).read_bytes() for part in ['.part00','.part01']),digest)
db=root/'Module2/Olist.sqlite'
write(db,lzma.decompress(db.with_suffix('.sqlite.xz').read_bytes()),'77339b5be4cd1e1e2718a6afc406e10d102c38475930afef6961196db5fa48be')
