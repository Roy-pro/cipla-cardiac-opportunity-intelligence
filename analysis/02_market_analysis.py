import pandas as pd
import numpy as np
import os

# =========================================================
# 1. LOAD DATA
# =========================================================

FILE_PATH = "data/Data Set_Ascend Season 4_2026.xlsx"

df = pd.read_excel(
    FILE_PATH,
    sheet_name="Cardiac"
)

print("\nDataset loaded:")
print(df.shape)


# =========================================================
# 2. CLEAN COLUMN NAMES
# =========================================================

df.columns = df.columns.str.strip()

print("\nColumns loaded successfully.")


# =========================================================
# 3. NUMERIC COLUMNS
# =========================================================

numeric_columns = [
    "MAT FEB'24",
    "MAT FEB'25",
    "MAT FEB'26",
    "MAT CP FEB'24",
    "MAT CP FEB'25",
    "MAT CP FEB'26",
    "QTY MAT FEB'24",
    "QTY MAT FEB'25",
    "QTY MAT FEB'26",
    "PR_DEC'25",
    "PR_JAN'26",
    "PR_FEB'26"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )


# =========================================================
# 4. BASIC MARKET INFORMATION
# =========================================================

print("\nCARDIAC SEGMENTS")
print("=" * 60)

for segment in sorted(
    df["CARDIAC SEGMENT"].dropna().unique()
):
    print("-", segment)


print("\nCARDIAC SUB-SEGMENTS")
print("=" * 60)

subsegments = sorted(
    df["CARDIAC SUB SEGMENTS"].dropna().unique()
)

for subsegment in subsegments:
    print("-", subsegment)

print(
    "\nNumber of sub-segments:",
    len(subsegments)
)


# =========================================================
# 5. IDENTIFY CIPLA
# =========================================================

cipla_companies = sorted(
    df[
        df["COMPANY"]
        .astype(str)
        .str.contains("CIPLA", case=False, na=False)
    ]["COMPANY"]
    .dropna()
    .unique()
)

print("\nCIPLA COMPANY NAMES FOUND")
print("=" * 60)

for company in cipla_companies:
    print("-", company)


# =========================================================
# 6. CREATE CIPLA FLAG
# =========================================================

df["IS_CIPLA"] = (
    df["COMPANY"]
    .astype(str)
    .str.contains(
        "CIPLA",
        case=False,
        na=False
    )
)


# =========================================================
# 7. AGGREGATE MARKET BY SUB-SEGMENT
# =========================================================

market = (
    df.groupby(
        "CARDIAC SUB SEGMENTS",
        dropna=False
    )
    .agg(
        market_2024=("MAT FEB'24", "sum"),
        market_2025=("MAT FEB'25", "sum"),
        market_2026=("MAT FEB'26", "sum"),

        real_market_2024=("MAT CP FEB'24", "sum"),
        real_market_2025=("MAT CP FEB'25", "sum"),
        real_market_2026=("MAT CP FEB'26", "sum"),

        volume_2024=("QTY MAT FEB'24", "sum"),
        volume_2025=("QTY MAT FEB'25", "sum"),
        volume_2026=("QTY MAT FEB'26", "sum"),

        companies=("COMPANY", "nunique"),
        brands=("BRANDS", "nunique"),
        molecules=("MOLECULE_DESC", "nunique")
    )
    .reset_index()
)


# =========================================================
# 8. MARKET GROWTH
# =========================================================

market["growth_24_25"] = (
    market["market_2025"]
    / market["market_2024"]
    - 1
)

market["growth_25_26"] = (
    market["market_2026"]
    / market["market_2025"]
    - 1
)

market["cagr_24_26"] = (
    (market["market_2026"] / market["market_2024"])
    ** 0.5
    - 1
)


# =========================================================
# 9. REAL DEMAND GROWTH
# =========================================================

market["real_growth_25_26"] = (
    market["real_market_2026"]
    / market["real_market_2025"]
    - 1
)


# =========================================================
# 10. VOLUME GROWTH
# =========================================================

market["volume_growth_25_26"] = (
    market["volume_2026"]
    / market["volume_2025"]
    - 1
)


# =========================================================
# 11. CIPLA PERFORMANCE
# =========================================================

cipla = (
    df[df["IS_CIPLA"]]
    .groupby(
        "CARDIAC SUB SEGMENTS",
        dropna=False
    )
    .agg(
        cipla_2024=("MAT FEB'24", "sum"),
        cipla_2025=("MAT FEB'25", "sum"),
        cipla_2026=("MAT FEB'26", "sum")
    )
    .reset_index()
)


# =========================================================
# 12. MERGE CIPLA DATA
# =========================================================

market = market.merge(
    cipla,
    on="CARDIAC SUB SEGMENTS",
    how="left"
)

for col in [
    "cipla_2024",
    "cipla_2025",
    "cipla_2026"
]:
    market[col] = market[col].fillna(0)


# =========================================================
# 13. CIPLA MARKET SHARE
# =========================================================

market["cipla_share_2026"] = (
    market["cipla_2026"]
    / market["market_2026"]
)


# =========================================================
# 14. CIPLA GROWTH
# =========================================================

market["cipla_growth_25_26"] = np.where(
    market["cipla_2025"] > 0,
    market["cipla_2026"]
    / market["cipla_2025"]
    - 1,
    np.nan
)


# =========================================================
# 15. CIPLA VS MARKET GROWTH
# =========================================================

market["growth_gap"] = (
    market["cipla_growth_25_26"]
    - market["growth_25_26"]
)


# =========================================================
# 16. COMPANY MARKET SHARES
# =========================================================

company_market = (
    df.groupby(
        [
            "CARDIAC SUB SEGMENTS",
            "COMPANY"
        ],
        dropna=False
    )["MAT FEB'26"]
    .sum()
    .reset_index()
)


company_market["company_share"] = (
    company_market["MAT FEB'26"]
    /
    company_market.groupby(
        "CARDIAC SUB SEGMENTS"
    )["MAT FEB'26"]
    .transform("sum")
)


# =========================================================
# 17. TOP 3 COMPANY SHARE
# =========================================================

top3_share = (
    company_market
    .sort_values(
        [
            "CARDIAC SUB SEGMENTS",
            "company_share"
        ],
        ascending=[True, False]
    )
    .groupby("CARDIAC SUB SEGMENTS")
    .head(3)
    .groupby("CARDIAC SUB SEGMENTS")["company_share"]
    .sum()
    .reset_index(name="top3_share")
)

market = market.merge(
    top3_share,
    on="CARDIAC SUB SEGMENTS",
    how="left"
)


# =========================================================
# 18. HHI — MARKET CONCENTRATION
# =========================================================

company_market["share_squared"] = (
    company_market["company_share"] ** 2
)

hhi = (
    company_market
    .groupby("CARDIAC SUB SEGMENTS")
    ["share_squared"]
    .sum()
    .reset_index(name="HHI")
)

market = market.merge(
    hhi,
    on="CARDIAC SUB SEGMENTS",
    how="left"
)


# =========================================================
# 19. CLEAN PERCENTAGES
# =========================================================

percentage_columns = [
    "growth_24_25",
    "growth_25_26",
    "cagr_24_26",
    "real_growth_25_26",
    "volume_growth_25_26",
    "cipla_share_2026",
    "cipla_growth_25_26",
    "growth_gap",
    "top3_share"
]

for col in percentage_columns:
    market[col] = (
        market[col]
        .replace(
            [np.inf, -np.inf],
            np.nan
        )
    )


# =========================================================
# 20. SORT BY MARKET SIZE
# =========================================================

market = market.sort_values(
    "market_2026",
    ascending=False
)


# =========================================================
# 21. SAVE OUTPUT
# =========================================================

os.makedirs(
    "outputs",
    exist_ok=True
)

output_file = (
    "outputs/subsegment_analysis.xlsx"
)

market.to_excel(
    output_file,
    index=False
)


# =========================================================
# 22. PRINT KEY RESULTS
# =========================================================

pd.set_option(
    "display.max_columns",
    None
)

pd.set_option(
    "display.width",
    200
)

pd.set_option(
    "display.float_format",
    lambda x: f"{x:,.4f}"
)


print("\n")
print("=" * 100)
print("SUB-SEGMENT MARKET ANALYSIS")
print("=" * 100)

print(
    market[
        [
            "CARDIAC SUB SEGMENTS",
            "market_2026",
            "growth_25_26",
            "cagr_24_26",
            "real_growth_25_26",
            "volume_growth_25_26",
            "companies",
            "cipla_share_2026",
            "cipla_growth_25_26",
            "growth_gap",
            "top3_share"
        ]
    ]
    .to_string(index=False)
)


print("\n")
print("=" * 100)
print("TOP 10 BY MARKET SIZE")
print("=" * 100)

print(
    market[
        [
            "CARDIAC SUB SEGMENTS",
            "market_2026",
            "growth_25_26",
            "cipla_share_2026"
        ]
    ]
    .head(10)
    .to_string(index=False)
)


print("\n")
print("=" * 100)
print("TOP 10 BY GROWTH")
print("=" * 100)

print(
    market[
        [
            "CARDIAC SUB SEGMENTS",
            "market_2026",
            "growth_25_26",
            "cagr_24_26",
            "cipla_share_2026"
        ]
    ]
    .sort_values(
        "growth_25_26",
        ascending=False
    )
    .head(10)
    .to_string(index=False)
)


print("\n")
print("=" * 100)
print("ANALYSIS COMPLETE")
print("=" * 100)

print(
    f"\nSaved to: {output_file}"
)