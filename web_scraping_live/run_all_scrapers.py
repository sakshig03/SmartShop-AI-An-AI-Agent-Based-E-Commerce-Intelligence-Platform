"""
============================================================
  MASTER SCRAPER BATCH RUNNER
  Executes all 50 scrapers sequentially one-by-one.
  All scrapers are set to PAGES = 1 and output to data/
============================================================
"""

import os
import sys
import glob
import subprocess
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Find all python scrapers except config.py, amazon_all.py, and this script
all_scrapers = sorted(glob.glob(os.path.join(BASE_DIR, "**", "*.py"), recursive=True))

scrapers_to_run = []
for f in all_scrapers:
    rel = os.path.relpath(f, BASE_DIR)
    if ".venv" in rel or "config.py" in rel or "amazon_all.py" in rel or rel.startswith("run_"):
        continue
    scrapers_to_run.append(f)

print("=" * 80)
print(f"  MASTER BATCH RUNNER — Starting execution of {len(scrapers_to_run)} scrapers")
print("=" * 80)

summary = []
env = os.environ.copy()
env["PYTHONPATH"] = BASE_DIR + (os.pathsep + env.get("PYTHONPATH", ""))

for idx, filepath in enumerate(scrapers_to_run, start=1):
    rel_path = os.path.relpath(filepath, BASE_DIR)
    print(f"\n[{idx}/{len(scrapers_to_run)}] Running: {rel_path}...", flush=True)
    
    start_time = time.time()
    
    try:
        # Run scraper process using current python interpreter
        result = subprocess.run(
            [sys.executable, filepath],
            cwd=BASE_DIR,
            env=env,
            capture_output=True,
            text=True,
            timeout=300  # 5 min max timeout per scraper
        )
        
        elapsed = round(time.time() - start_time, 1)
        
        if result.returncode == 0:
            print(f"  ✅ SUCCESS ({elapsed}s)")
            summary.append((rel_path, "SUCCESS", elapsed, ""))
        else:
            err_msg = result.stderr.strip().split("\n")[-1] if result.stderr else "Non-zero exit code"
            print(f"  ⚠️ FAILED ({elapsed}s): {err_msg}")
            summary.append((rel_path, "FAILED", elapsed, err_msg))
            
    except subprocess.TimeoutExpired:
        print("  ❌ TIMEOUT (exceeded 5 mins)")
        summary.append((rel_path, "TIMEOUT", 300, "Timeout exceeded"))
    except Exception as e:
        print(f"  ❌ ERROR: {e}")
        summary.append((rel_path, "ERROR", 0, str(e)))

print("\n" + "=" * 80)
print("  FINAL SCRAPING SUMMARY REPORT")
print("=" * 80)
print(f"{'SCRAPER':<45} | {'STATUS':<10} | {'TIME(s)':<8} | {'INFO'}")
print("-" * 80)

success_cnt = 0
for rel, status, elapsed, err in summary:
    if status == "SUCCESS":
        success_cnt += 1
    print(f"{rel:<45} | {status:<10} | {elapsed:<8} | {err[:30]}")

print("=" * 80)
print(f"Completed: {success_cnt}/{len(scrapers_to_run)} scrapers succeeded!")
print(f"Centralized CSV files updated in: {os.path.join(BASE_DIR, 'data')}")
print("=" * 80)
