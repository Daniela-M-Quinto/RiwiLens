import pandas as pd
import numpy as np
from pathlib import Path

# Script: randomize date-like columns in CSV files under exports/ and cleaned/
# Purpose: avoid identical timestamps while keeping realistic distributions


def is_date_column(series):
    # check name and sample heuristics to detect date-like columns
    name = str(series.name).lower()
    if 'date' in name or 'fecha' in name or 'time' in name:
        return True
    # Prefer string-like columns: avoid treating pure numeric ID columns as dates
    if pd.api.types.is_numeric_dtype(series):
        return False
    # Heuristic: check sample for typical date characters
    sample = series.dropna().astype(str).head(200).tolist()
    if not sample:
        return False
    score = sum(1 for s in sample if any(ch in s for ch in ['-','/','T',':','+']))
    if score / len(sample) > 0.2:
        return True
    try:
        parsed = pd.to_datetime(series, errors='coerce')
        return parsed.notna().sum() > 0
    except Exception:
        return False


def randomize_dates(n, start='2020-01-01', end=None):
    # return n random dates (repeats allowed)
    if end is None:
        end = pd.Timestamp.today().normalize()
    date_range = pd.date_range(start=start, end=end, freq='D')
    choices = np.random.choice(date_range, size=n, replace=True)
    return pd.to_datetime(choices)


def process_csv(path: Path):
    try:
        df = pd.read_csv(path)
    except Exception as e:
        print(f"Skipping {path} (read error): {e}")
        return False
    changed = False
    # inspect each column and apply changes to date-like columns only
    for col in df.columns:
        try:
            is_date = is_date_column(df[col])
            parsed = pd.to_datetime(df[col], errors='coerce')
            nonnull = parsed.notna().sum()
            drop = parsed.dropna()
            nunique = drop.nunique()
            first = drop.iloc[0] if len(drop) else None
            print(f"Inspecting {path.name}.{col}: is_date={is_date}, nonnull={nonnull}, nunique={nunique}")
            if not is_date:
                continue
            # Force replace when all values identical
            all_equal = (nunique == 1 and nonnull > 0)
            # If a single value dominates too much, perturb a subset so not all equal
            dominant_frac = 0.0
            if nonnull > 0 and nunique > 0:
                vc = drop.value_counts()
                dominant_frac = float(vc.iloc[0]) / nonnull
            # Consider high dominance when a single value appears in >50% of non-null rows
            high_dominance = dominant_frac > 0.5

            low_unique = (nunique <= 20 and nonnull > 0)

            if all_equal:
                # if all values identical -> replace all rows with random dates
                print(f"-> Column {path.name}.{col} is identical across rows; randomizing all values")
                df[col] = randomize_dates(len(df))
                changed = True
            elif high_dominance or low_unique:
                # Replace a portion of rows to introduce variety while allowing repeats
                dom_val = drop.value_counts().index[0]
                mask_dom = parsed == dom_val
                idx_dom = np.where(mask_dom)[0]
                # fraction to replace: 30% if low_unique, otherwise 50%
                frac = 0.3 if low_unique else 0.5
                n_replace = max(1, int(len(idx_dom) * frac))
                replace_idx = np.random.choice(idx_dom, size=n_replace, replace=False)
                new_dates = randomize_dates(len(replace_idx))
                # inject random dates for a subset of dominant-value rows
                df.loc[replace_idx, col] = new_dates
                print(f"-> Column {path.name}.{col} had dominant_frac={dominant_frac:.2f}, nunique={nunique}; replaced {n_replace} rows")
                changed = True
        except Exception as e:
            continue
    if changed:
        df.to_csv(path, index=False)
        print(f"Randomized dates in {path}")
    else:
        print(f"No date columns changed for {path}")
    return changed


if __name__ == '__main__':
    base_dirs = [Path('exports'), Path('cleaned')]
    for d in base_dirs:
        if not d.exists():
            continue
        for f in sorted(d.glob('*.csv')):
            process_csv(f)
