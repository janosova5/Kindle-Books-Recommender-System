"""
STEP 1: Download and verify the Amazon Reviews'23 data (Kindle_Store) directly to the server.
Run in a notebook:  %run kindle_download.py
- files that are already downloaded and verified are skipped (the script can be rerun at any time)
- an interrupted download resumes where it stopped
"""
import gzip
import os
import subprocess

BASE = "https://mcauleylab.ucsd.edu/public_datasets/data/amazon_2023"
FILES = {
    "Kindle_Store.csv.gz":        f"{BASE}/benchmark/5core/rating_only/Kindle_Store.csv.gz",
    "meta_Kindle_Store.jsonl.gz": f"{BASE}/raw/meta_categories/meta_Kindle_Store.jsonl.gz",
    "Kindle_Store.jsonl.gz":      f"{BASE}/raw/review_categories/Kindle_Store.jsonl.gz",
}
OK_MARK = ".ok"   # marker that the file has already been verified


def verify_gz(path):
    """Reads the whole archive; an incomplete archive ends with EOFError."""
    n = 0
    try:
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for n, _ in enumerate(f, 1):
                if n % 2_000_000 == 0:
                    print(f"    verifying... {n:,} lines")
    except (EOFError, OSError) as e:
        print(f"    ERROR: {e}")
        return None
    return n


for name, url in FILES.items():
    print(f"\n=== {name} ===")
    if os.path.exists(name + OK_MARK):
        print("  already downloaded and verified, skipping")
        continue
    for attempt in range(1, 6):
        print(f"  downloading (attempt {attempt})...")
        subprocess.run(["curl", "-L", "-C", "-", "-sS", "-o", name, url])
        size = os.path.getsize(name) / 1e9 if os.path.exists(name) else 0
        print(f"  size: {size:.2f} GB, verifying integrity...")
        rows = verify_gz(name)
        if rows:
            print(f"  OK: {rows:,} lines")
            open(name + OK_MARK, "w").write(str(rows))
            break
        print("  the file is incomplete, resuming the download")
    else:
        print("  FAILED - check the connection and run the script again")

# clean-up of old (possibly truncated) files uploaded through the browser
for old in ["meta_Kindle_Store.jsonl", "Kindle_Store.jsonl"]:
    if os.path.exists(old):
        print(f"\nWARNING: found an old file {old}. It is probably incomplete, "
              f"consider deleting it: os.remove('{old}')")
if os.path.exists("Kindle_Store.csv"):
    print("\nWARNING: the file Kindle_Store.csv (uploaded through the browser) may be incomplete. "
          "The scripts use the verified Kindle_Store.csv.gz; the old CSV can be deleted.")
print("\nSTEP 1 DONE")
