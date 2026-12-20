"""Optional read-only viewer. Run with --capture to refresh the evidence images."""
import sys, sqlite3
from pathlib import Path
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QLabel, QComboBox,
                             QPlainTextEdit, QTableWidget, QTableWidgetItem, QHeaderView,
                             QAbstractItemView)
root=Path(__file__).resolve().parent
db=sqlite3.connect((root/'Olist.sqlite').as_uri()+'?mode=ro',uri=True)
def read(n):
    return [q.strip()+';' for q in next((root/'sql').glob(n+'*.sql')).read_text().split(';') if q.strip()]
queries=read('04')+read('05')+read('03')
app=QApplication(sys.argv)
win=QWidget()
win.setWindowTitle('Olist | Query viewer')
win.setStyleSheet("""QWidget{font:18px 'DejaVu Sans';background:#f4f8fa;color:#183452}
QComboBox{background:white;padding:6px}QPlainTextEdit{background:#15334a;color:white;font:17px 'DejaVu Sans Mono';padding:8px}
QHeaderView::section{background:#076c67;color:white;padding:5px}QTableWidget{background:white;gridline-color:#ccd8dd}""")
layout=QVBoxLayout(win)
layout.addWidget(QLabel('Olist.sqlite    /    SQLite '+sqlite3.sqlite_version+'    /    Read only'))
choice=QComboBox()
labels=['Q1   Purchase months','Q2   Customer states','Q3   Category rankings','Q4   Freight ratio','Q5   Basket size','KPIs   Delivered orders','Database integrity','Foreign key violations','Table sizes','Duplicate keys','Order consistency','Status totals']
choice.addItems(labels)
layout.addWidget(choice)
code=QPlainTextEdit()
code.setReadOnly(True)
layout.addWidget(code)
grid=QTableWidget()
grid.setEditTriggers(QAbstractItemView.NoEditTriggers)
grid.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
layout.addWidget(grid)
msg=QLabel()
layout.addWidget(msg)
def execute(i):
    q=queries[i]
    code.setPlainText(q)
    cur=db.execute(q)
    rows=cur.fetchall()
    grid.clear()
    grid.setColumnCount(len(cur.description))
    grid.setHorizontalHeaderLabels([x[0] for x in cur.description])
    grid.setRowCount(len(rows))
    for y,row in enumerate(rows):
        for x,v in enumerate(row):
            grid.setItem(y,x,QTableWidgetItem(str(v)))
    msg.setText(f'{len(rows)} row(s) returned    /    '+('04_analysis.sql' if i<5 else '05_kpis.sql' if i==5 else '03_checks.sql'))
    grid.setFixedHeight(max(88,40+len(rows)*31))
    code.setFixedHeight(52+24*sum(max(1,(len(l)+95)//96) for l in q.splitlines()))
    win.adjustSize()
    win.resize(1100,win.sizeHint().height())
choice.currentIndexChanged.connect(execute)
execute(0)
win.show()
if '--capture' in sys.argv:
    (root/'evidence').mkdir(exist_ok=True)
    for i in range(len(queries)):
        choice.setCurrentIndex(i)
        app.processEvents()
        win.resize(1100,win.sizeHint().height())
        app.processEvents()
        if code.verticalScrollBar().maximum(): raise RuntimeError(labels[i])
        if not win.grab().save(str(root/'evidence'/f'query_{i+1:02}.png')): raise IOError('save')
else: app.exec_()
