"""
STEP 3: Reduce the large Amazon Reviews'23 files (Kindle_Store) to the 5-core subset.
The files are read LINE BY LINE (streaming), so they are NEVER loaded into RAM as a whole.
Works directly with .jsonl.gz - no need to unpack them.

Input  (in the same folder):
  Kindle_Store.csv.gz            - 5-core ID file
  meta_Kindle_Store.jsonl.gz     - book metadata
  Kindle_Store.jsonl.gz          - full reviews
Output:
  meta_kindle_5core.parquet      - metadata only for books in the 5-core
  reviews_kindle_5core.parquet   - reviews only for user-book pairs in the 5-core

Run in a notebook:  %run kindle_filter_to_parquet.py
"""
import gzip
import json
import os

import duckdb
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

CORE = "Kindle_Store.csv" if os.path.exists("Kindle_Store.csv") else "Kindle_Store.csv.gz"
META = "meta_Kindle_Store.jsonl.gz"
REV = "Kindle_Store.jsonl.gz"

KEEP_TEXT = True      # False = without review texts (the result is much smaller)
MAX_CHARS = 2000      # review text cut to N characters (None = full text)
CHUNK = 200_000       # how many rows to keep in memory before writing

# ---------- 1. IDs from the 5-core ----------
core = pd.read_csv(CORE, usecols=["user_id", "parent_asin"])
USERS = set(core.user_id.unique())
ITEMS = set(core.parent_asin.unique())
del core
print(f"5-core: {len(USERS):,} users, {len(ITEMS):,} books")


def opener(path):
    if path.endswith(".gz"):
        return gzip.open(path, "rt", encoding="utf-8")
    return open(path, encoding="utf-8")


def to_float(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def to_json_str(x):
    return json.dumps(x, ensure_ascii=False) if x not in (None, [], {}) else None


def stream_to_parquet(path, out, schema, row_fn):
    """Reads JSONL line by line; row_fn returns a dict or None (= drop)."""
    writer, buf, kept, total = None, [], 0, 0
    with opener(path) as f:
        for line in f:
            total += 1
            row = row_fn(json.loads(line))
            if row is not None:
                buf.append(row)
                kept += 1
            if len(buf) >= CHUNK:
                writer = writer or pq.ParquetWriter(out, schema, compression="zstd")
                writer.write_table(pa.Table.from_pylist(buf, schema=schema))
                buf = []
            if total % 1_000_000 == 0:
                print(f"  {path}: read {total:,}, kept {kept:,}")
    if buf:
        writer = writer or pq.ParquetWriter(out, schema, compression="zstd")
        writer.write_table(pa.Table.from_pylist(buf, schema=schema))
    if writer:
        writer.close()
    print(f"DONE {out}: {kept:,} of {total:,} rows, "
          f"{os.path.getsize(out)/1e6:.0f} MB")


# ---------- 2. Metadata ----------
META_SCHEMA = pa.schema([
    ("parent_asin", pa.string()), ("title", pa.string()),
    ("main_category", pa.string()), ("average_rating", pa.float64()),
    ("rating_number", pa.float64()), ("price", pa.float64()),
    ("store", pa.string()), ("author", pa.string()),
    ("categories", pa.string()), ("details", pa.string()),
    ("description", pa.string()), ("features", pa.string()),
    ("n_images", pa.int32()),
])


def meta_row(r):
    if r.get("parent_asin") not in ITEMS:
        return None
    return {
        "parent_asin": r.get("parent_asin"),
        "title": r.get("title"),
        "main_category": r.get("main_category"),
        "average_rating": to_float(r.get("average_rating")),
        "rating_number": to_float(r.get("rating_number")),
        "price": to_float(r.get("price")),
        "store": r.get("store"),
        "author": to_json_str(r.get("author")),     # if the field exists
        "categories": " > ".join(r.get("categories") or []) or None,
        "details": to_json_str(r.get("details")),   # publisher, language, number of pages...
        "description": " ".join(r.get("description") or []) or None,
        "features": " ".join(r.get("features") or []) or None,
        "n_images": len(r.get("images") or []),     # the images themselves are dropped
    }


stream_to_parquet(META, "meta_kindle_5core.parquet", META_SCHEMA, meta_row)

# ---------- 3. Reviews ----------
REV_SCHEMA = pa.schema([
    ("user_id", pa.string()), ("parent_asin", pa.string()),
    ("timestamp", pa.int64()), ("rating", pa.float32()),
    ("verified_purchase", pa.bool_()), ("helpful_vote", pa.int64()),
    ("n_images", pa.int32()), ("title", pa.string()), ("text", pa.string()),
])


def rev_row(r):
    if r.get("user_id") not in USERS or r.get("parent_asin") not in ITEMS:
        return None
    text = r.get("text") if KEEP_TEXT else None
    if text and MAX_CHARS:
        text = text[:MAX_CHARS]
    return {
        "user_id": r.get("user_id"),
        "parent_asin": r.get("parent_asin"),
        "timestamp": r.get("timestamp", r.get("sort_timestamp")),
        "rating": to_float(r.get("rating")),
        "verified_purchase": r.get("verified_purchase"),
        "helpful_vote": r.get("helpful_vote", r.get("helpful_votes")),
        "n_images": len(r.get("images") or []),
        "title": r.get("title") if KEEP_TEXT else None,
        "text": text,
    }


stream_to_parquet(REV, "reviews_tmp.parquet", REV_SCHEMA, rev_row)

# ---------- 4. Exact intersection with the 5-core (user + book) via DuckDB, outside RAM ----------
duckdb.sql(f"""
    COPY (
        SELECT r.* FROM 'reviews_tmp.parquet' r
        SEMI JOIN read_csv_auto('{CORE}') c USING (user_id, parent_asin)
    ) TO 'reviews_kindle_5core.parquet' (FORMAT parquet, COMPRESSION zstd)
""")
os.remove("reviews_tmp.parquet")
n = duckdb.sql("SELECT count(*) FROM 'reviews_kindle_5core.parquet'").fetchone()[0]
print(f"DONE reviews_kindle_5core.parquet: {n:,} reviews "
      f"(the 5-core CSV has ~16.1M; difference = duplicates removed by the dataset authors)")
