"""Refresh Module 2 staging inputs from the local Module 1 cleaned tables."""
from pathlib import Path
from shutil import copyfile
root=Path(__file__).resolve().parent
dest=root/'Module2/input'
dest.mkdir(parents=True, exist_ok=True)
for name in ('integrated_items.csv','orders.csv','order_items.csv'):
    copyfile(root/'Module1/clean'/name,dest/name)
