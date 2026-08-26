"""
============================================================
  FLIPKART BATCH SCRAPER RUNNER (TEST MODE)
  Runs all Flipkart scrapers. TEST_LIMIT=5 in each file.
============================================================
"""

import os, sys, glob, subprocess, time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

all_scrapers = sorted(glob.glob(os.path.join(BASE_DIR, "flipkart", "**", "*.py"), recursive=True))
scrapers_to_run = [f for f in all_scrapers if "__" not in f]

print("=" * 80)
print(f"  FLIPKART RUNNER — {len(scrapers_to_run)} scrapers")
print("=" * 80)

summary = []
env = os.environ.copy()
env["PYTHONPATH"] = BASE_DIR + (os.pathsep + env.get("PYTHONPATH", ""))

for idx, filepath in enumerate(scrapers_to_run, start=1):
    rel_path = os.path.relpath(filepath, BASE_DIR)
    print(f"\n[{idx}/{len(scrapers_to_run)}] Running: {rel_path}...", flush=True)
    start = time.time()
    try:
        result = subprocess.run([sys.executable, filepath], cwd=BASE_DIR, env=env, timeout=600)
        elapsed = round(time.time() - start, 1)
        if result.returncode == 0:
            print(f"  ✅ SUCCESS ({elapsed}s)", flush=True)
            summary.append((rel_path, "SUCCESS", elapsed, ""))
        else:
            print(f"  ⚠️ FAILED ({elapsed}s)", flush=True)
            summary.append((rel_path, "FAILED", elapsed, f"Exit {result.returncode}"))
    except subprocess.TimeoutExpired:
        summary.append((rel_path, "TIMEOUT", 600, "Timeout"))
    except Exception as e:
        summary.append((rel_path, "ERROR", 0, str(e)))

print("\n" + "=" * 80)
print("  FLIPKART SUMMARY")
print("=" * 80)
print(f"{'SCRAPER':<45} | {'STATUS':<10} | {'TIME(s)':<8} | INFO")
print("-" * 80)
success = 0
for rel, status, elapsed, err in summary:
    if status == "SUCCESS": success += 1
    print(f"{rel:<45} | {status:<10} | {elapsed:<8} | {err[:25]}")
print("=" * 80)
print(f"Completed: {success}/{len(scrapers_to_run)} scrapers succeeded!")
print("=" * 80)
