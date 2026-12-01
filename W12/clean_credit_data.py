import numpy as np
import pandas as pd
from pathlib import Path

RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)

BASE_DIR = Path(__file__).resolve().parent
SOURCE = BASE_DIR.parent / "re" / "credit-dirty.csv"
if not SOURCE.exists():
    SOURCE = Path("credit-dirty.csv")
OUTPUT = BASE_DIR / "credit-clean.csv"

REQUIRED = ["ID", "PAY_0", "default"]


def parse_signup(value):
    text = str(value).strip()
    if text == "" or text.lower() == "not-a-date":
        return pd.NaT
    for fmt in (
        "%m/%d/%Y",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y/%m/%d %H:%M%z",
    ):
        try:
            parsed = pd.to_datetime(text, format=fmt, utc=True)
            return parsed
        except (ValueError, TypeError):
            continue
    return pd.NaT


def main():
    df = pd.read_csv(SOURCE, dtype="string", keep_default_na=False)

    missing_columns = sorted(set(REQUIRED) - set(df.columns))
    if missing_columns:
        raise ValueError(f"缺少必要欄位：{missing_columns}")

    before = len(df)

    # ID: isolate blank keys and keep only the first exact duplicate export row.
    id_text = df["ID"].str.strip()
    blank_id = id_text.eq("")
    duplicate_id = (~blank_id) & df.duplicated(subset=["ID"], keep="first")

    quarantine = df[blank_id | duplicate_id].copy()
    quarantine["reason"] = np.where(
        quarantine.index.isin(df.index[blank_id]),
        "blank_ID",
        "duplicate_ID_keep_first",
    )

    clean = df[~(blank_id | duplicate_id)].copy()

    blank_id_count = int(blank_id.sum())
    duplicate_id_count = int(duplicate_id.sum())

    # Null out values that are unknown rather than inventing a category or number.
    clean["AGE"] = clean["AGE"].str.strip().where(
        ~clean["AGE"].str.strip().isin(["", "-1", "unknown"])
    )
    clean["MARITAL_STATUS"] = clean["MARITAL_STATUS"].str.strip().where(
        ~clean["MARITAL_STATUS"].str.strip().isin(["", "??", "NULL"])
    )
    clean["PAY_0"] = clean["PAY_0"].str.strip().where(
        ~clean["PAY_0"].str.strip().isin(["", "late"])
    )
    clean["BILL_AMT1"] = clean["BILL_AMT1"].str.strip().where(
        ~clean["BILL_AMT1"].str.strip().isin(["", "n/a"])
    )

    clean["signup_at"] = clean["signup_at"].apply(parse_signup)
    clean["signup_at"] = pd.to_datetime(clean["signup_at"], utc=True).dt.strftime("%Y-%m-%dT%H:%M:%SZ")

    # Convert fields to schema types.
    clean["ID"] = clean["ID"].str.strip()
    clean["AGE"] = pd.to_numeric(clean["AGE"], errors="coerce").astype("Int64")
    clean["PAY_0"] = pd.to_numeric(clean["PAY_0"], errors="coerce").astype("Int64")
    clean["BILL_AMT1"] = pd.to_numeric(clean["BILL_AMT1"], errors="coerce").astype("Float64")
    clean["default"] = pd.to_numeric(clean["default"], errors="coerce").astype("Int64")

    # The field was explicitly identified as post-event leakage and is removed.
    clean = clean.drop(columns=["LEAK_FUTURE_DEFAULT"])

    missing_mask = clean[REQUIRED].isna().any(axis=1)
    missing_rate = float(missing_mask.mean())

    clean.to_csv(OUTPUT, index=False)

    print(f"處理前總列數：{before}")
    print(f"處理後總列數：{len(clean)}")
    print(f"空白 ID 隔離：{blank_id_count}")
    print(f"重複 ID 隔離（保留每組首筆）：{duplicate_id_count}")
    print(f"隔離／排除總列數：{len(quarantine)}")
    print(f"missing_rate：{missing_rate:.6f} ({missing_rate:.2%})")
    print("缺漏率計算：ID、PAY_0、default 任一欄為空值的列數 / 輸出總列數")
    print("剩餘空值比例：")
    for column in clean.columns:
        rate = clean[column].isna().mean()
        if rate:
            print(f"  {column}: {rate:.6f} ({rate:.2%})")


if __name__ == "__main__":
    main()
