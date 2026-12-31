"""Reproduce all three modules from the included sources. Requires pandas 2.2.3."""
from pathlib import Path
import subprocess, sys
root=Path(__file__).resolve().parent
for script in ('restore.py','Module1/code/etl.py','Module1/code/summary.py','Module1/code/tableau.py','prepare_inputs.py','Module2/build.py','Module3/build.py'):
    subprocess.run([sys.executable,str(root/script)],check=True,cwd=root)
