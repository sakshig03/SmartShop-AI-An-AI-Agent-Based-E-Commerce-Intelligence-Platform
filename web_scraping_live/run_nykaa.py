"""
============================================================
  NYKAA BATCH SCRAPER RUNNER
  Executes all Nykaa scrapers sequentially.
============================================================
"""

import os
import sys
import glob
import subprocess
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Find all python scrapers in nykaa directory
all_scrapers = sorted(glob.glob(os.path.join(BASE_DIR, "nykaa", "**", "*.py"), recursive=True))

scrapers_to_run = [f for f in all_scrapers if not os.path.basename(f).startswith("__")]

print("=" * 80)
print(f"  NYKAA RUNNER — Starting execution of {len(scrapers_to_run)} scrapers")
print("=" * 80)

summary = []

# Prepare environment with PYTHONPATH set to BASE_DIR so scrapers can import config
env = os.environ.copy()
env["PYTHONPATH"] = BASE_DIR + (os.pathsep + env["PYTHONPATH"] if "PYTHONPATH" in env else "")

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
            timeout=600  # 10 min max timeout per scraper
        )
        
        elapsed = round(time.time() - start_time, 1)
        
        if result.returncode == 0:
            print(f"  ✅ SUCCESS ({elapsed}s)", flush=True)
            summary.append((rel_path, "SUCCESS", elapsed, ""))
        else:
            print(f"  ⚠️ FAILED ({elapsed}s)", flush=True)
            summary.append((rel_path, "FAILED", elapsed, f"Exit code {result.returncode}"))
            
    except subprocess.TimeoutExpired:
        print("  ❌ TIMEOUT (exceeded 10 mins)", flush=True)
        summary.append((rel_path, "TIMEOUT", 600, "Timeout exceeded"))
    except Exception as e:
        print(f"  ❌ ERROR: {e}", flush=True)
        summary.append((rel_path, "ERROR", 0, str(e)))

print("\n" + "=" * 80, flush=True)
print("  NYKAA SCRAPING SUMMARY REPORT", flush=True)
print("=" * 80, flush=True)
print(f"{'SCRAPER':<45} | {'STATUS':<10} | {'TIME(s)':<8} | {'INFO'}", flush=True)
print("-" * 80, flush=True)

success_cnt = 0
for rel, status, elapsed, err in summary:
    if status == "SUCCESS":
        success_cnt += 1
    print(f"{rel:<45} | {status:<10} | {elapsed:<8} | {err[:30]}", flush=True)

print("=" * 80, flush=True)
print(f"Completed: {success_cnt}/{len(scrapers_to_run)} scrapers succeeded!", flush=True)
print(f"Centralized CSV files updated in: {os.path.join(BASE_DIR, 'data')}", flush=True)
print("=" * 80, flush=True)

