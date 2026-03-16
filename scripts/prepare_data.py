#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Prepare / clean MIMIC-IV chartevents vitals.

Example:
python scripts/prepare_data.py \
  --input data/mimic-iv-demo/icu/chartevents.csv \
  --output data/processed/vitals_clean.csv \
  --items 220045,220277,220050,220051,223761,220210
"""

from __future__ import annotations

import argparse
import os
import sys
from typing import Dict, Tuple, List, Optional

import pandas as pd


# Mapping ITEMID -> metric label
DEFAULT_ITEMID_TO_METRIC: Dict[int, str] = {
    220045: "HR",        # bpm
    220277: "SPO2",      # %
    220050: "ABP_SYS",   # mmHg (arterial blood pressure systolic)
    220051: "ABP_MEAN",  # mmHg (arterial blood pressure mean)
    223761: "TEMP_C",    # °C
    220210: "RR",        # /min
}

# Outlier ranges by metric (filters "aberrant" values, not "normal ranges")
METRIC_RANGES: Dict[str, Tuple[float, float]] = {
    "HR": (20, 200),
    "SPO2": (50, 100),
    "ABP_SYS": (40, 250),
    "ABP_MEAN": (30, 200),
    "TEMP_C": (30, 43),
    "RR": (4, 60),
}


def parse_items(items_str: str) -> List[int]:
    parts = [p.strip() for p in items_str.split(",") if p.strip()]
    if not parts:
        raise ValueError("Empty --items value.")
    try:
        return [int(p) for p in parts]
    except ValueError as e:
        raise ValueError(f"Invalid --items value: {items_str}. Expected comma-separated integers.") from e


def ensure_parent_dir(path: str) -> None:
    parent = os.path.dirname(os.path.abspath(path))
    if parent and not os.path.exists(parent):
        os.makedirs(parent, exist_ok=True)


def clean_dataframe(df: pd.DataFrame, itemid_to_metric: Dict[int, str]) -> pd.DataFrame:
    required_cols = {
        "subject_id", "hadm_id", "stay_id",
        "charttime", "itemid", "value", "valuenum", "valueuom"
    }
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(
            f"Missing columns in input CSV: {sorted(missing)}. Found columns: {list(df.columns)}"
        )

    # 1) Filtrage par ITEMID
    df = df[df["itemid"].isin(itemid_to_metric.keys())].copy()
    if df.empty:
        return df

    # 2) Suppression des valeurs nulles (valuenum)
    df = df[df["valuenum"].notna()].copy()

    # Types / conversions
    df["itemid"] = df["itemid"].astype("int64")
    df["valuenum"] = pd.to_numeric(df["valuenum"], errors="coerce")
    df = df[df["valuenum"].notna()].copy()

    df["charttime"] = pd.to_datetime(df["charttime"], errors="coerce")
    df = df[df["charttime"].notna()].copy()

    # Metric label
    df["metric"] = df["itemid"].map(itemid_to_metric).astype("string")

    # 3) Filtrage des valeurs aberrantes par métrique
    keep = pd.Series(True, index=df.index)
    for metric, (lo, hi) in METRIC_RANGES.items():
        m = df["metric"] == metric
        keep &= (~m) | (df.loc[m, "valuenum"].between(lo, hi, inclusive="both"))
    df = df[keep].copy()

    # 4) Tri chronologique
    df.sort_values(["subject_id", "stay_id", "charttime"], inplace=True)

    # Colonnes de sortie
    out_cols = [
        "subject_id", "hadm_id", "stay_id",
        "charttime", "itemid", "metric",
        "value", "valuenum", "valueuom"
    ]
    return df[out_cols]


def main() -> int:
    parser = argparse.ArgumentParser(description="Clean and prepare MIMIC-IV chartevents vitals.")
    parser.add_argument("--input", required=True, help="Path to input chartevents.csv")
    parser.add_argument("--output", required=True, help="Path to output cleaned CSV")
    parser.add_argument("--items", required=True, help="Comma-separated ITEMIDs to keep")
    parser.add_argument(
        "--chunksize",
        type=int,
        default=250_000,
        help="Read CSV in chunks to reduce memory usage (default: 250000). Use 0 to disable.",
    )
    args = parser.parse_args()

    input_path: str = args.input
    output_path: str = args.output
    items: List[int] = parse_items(args.items)

    if not os.path.exists(input_path):
        print(f"[ERROR] Input file not found: {input_path}", file=sys.stderr)
        return 2

    # Build ITEMID -> metric mapping (fallback for unknowns)
    itemid_to_metric: Dict[int, str] = {}
    for it in items:
        itemid_to_metric[it] = DEFAULT_ITEMID_TO_METRIC.get(it, f"ITEM_{it}")

    ensure_parent_dir(output_path)

    usecols = [
        "subject_id", "hadm_id", "stay_id",
        "charttime", "itemid", "value", "valuenum", "valueuom"
    ]
    dtype = {
        "subject_id": "int64",
        "hadm_id": "Int64",
        "stay_id": "Int64",
        "itemid": "int64",
        "value": "string",
        "valuenum": "float64",
        "valueuom": "string",
    }

    total_in = 0
    total_out = 0
    wrote_header = False

    chunksize: Optional[int] = None if args.chunksize == 0 else args.chunksize

    if chunksize is None:
        df = pd.read_csv(input_path, usecols=usecols, dtype=dtype, low_memory=False)
        total_in = len(df)
        df_clean = clean_dataframe(df, itemid_to_metric)
        total_out = len(df_clean)
        df_clean.to_csv(output_path, index=False)
    else:
        reader = pd.read_csv(
            input_path,
            usecols=usecols,
            dtype=dtype,
            chunksize=chunksize,
            low_memory=False,
        )
        for chunk in reader:
            total_in += len(chunk)

            # Filtre ITEMID le plus tôt possible (perf)
            chunk = chunk[chunk["itemid"].isin(itemid_to_metric.keys())]
            if chunk.empty:
                continue

            chunk_clean = clean_dataframe(chunk, itemid_to_metric)
            if chunk_clean.empty:
                continue

            total_out += len(chunk_clean)
            chunk_clean.to_csv(
                output_path,
                index=False,
                mode="a",
                header=not wrote_header,
            )
            wrote_header = True

    # Stats de contrôle rapides
    df_check = pd.read_csv(output_path)
    print("[OK] Done.")
    print(f"  Input rows read:      {total_in:,}")
    print(f"  Output rows written:  {total_out:,}")
    print(f"  Unique patients:      {df_check['subject_id'].nunique():,}")
    print(f"  Unique stays:         {df_check['stay_id'].nunique():,}")
    print(f"  Unique metrics:       {df_check['metric'].nunique():,}")
    print(f"  Time span:            {df_check['charttime'].min()} -> {df_check['charttime'].max()}")
    print(f"  Saved to: {output_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
