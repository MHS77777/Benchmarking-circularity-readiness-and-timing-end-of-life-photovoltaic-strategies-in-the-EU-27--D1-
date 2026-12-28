"""Run every Revision 1 analysis in order and write results/rev1/RESULTS_R1.md.
Usage (from the code folder):  python rev1_run_all.py
The submitted results in results/ must be present (run reproduce.sh first if they are not)."""
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
for script in ["rev1_layer_a.py", "rev1_layer_b.py", "rev1_coupling.py", "rev1_layer_c.py", "rev1_report.py", "rev1_claims.py"]:
    t = time.time()
    r = subprocess.run([sys.executable, script], cwd=HERE, capture_output=True, text=True)
    print(f"{script}: exit {r.returncode} in {time.time() - t:.1f} s")
    if r.returncode != 0:
        print(r.stderr[-3000:])
        sys.exit(1)
print("All Revision 1 analyses completed. See results/rev1/RESULTS_R1.md and CLAIMS_R1.md")
