import pandas as pd
import numpy as np

# =========================================================
# LOAD RAW CARDIAC DATA
# =========================================================

FILE_PATH = "data/Data Set_Ascend Season 4_2026.xlsx"

df = pd.read_excel(
    FILE_PATH,
    sheet_name="Cardiac"
)

df.columns = df.columns.str.strip()


# =========================================================
# NUMERIC CLEANING
# =========================================================

numeric_cols = [
    "MAT FEB'24",
    "MAT FEB'25",
    "MAT FEB'26",
    "MAT CP FEB'24",
    "MAT CP FEB'25",
    "MAT CP FEB'26",
    "QTY MAT FEB'24",
    "QTY MAT FEB'25",
    "QTY MAT FEB'26"
]

for col in numeric_cols:
    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )


# =========================================================
# TOP 5 FROM OUR MODEL
# =========================================================

top5 = [
    "Statins Comb.",
    "AHT Dual Comb.",
    "AHT Triple / Poly Comb.",
    "Statins Plain",
    "Oth. Lipid Red."
]

df = df[
    df["CARDIAC SUB SEGMENTS"].isin(top5)
].copy()


# =========================================================
# MOLECULE-LEVEL MARKET
# =========================================================

molecule = (
    df.groupby(
        [
            "CARDIAC SUB SEGMENTS",
            "MOLECULE_DESC"
        ],
        dropna=False
    )
    .agg(
        market_2024=("MAT FEB'24", "sum"),
        market_2025=("MAT FEB'25", "sum"),
        market_2026=("MAT FEB'26", "sum"),

        real_2025=("MAT CP FEB'25", "sum"),
        real_2026=("MAT CP FEB'26", "sum"),

        volume_2025=("QTY MAT FEB'25", "sum"),
        volume_2026=("QTY MAT FEB'26", "sum"),

        companies=("COMPANY", "nunique")
    )
    .reset_index()
)


# =========================================================
# GROWTH
# =========================================================

molecule["growth"] = np.where(
    molecule["market_2025"] > 0,
    molecule["market_2026"]
    / molecule["market_2025"]
    - 1,
    np.nan
)

molecule["cagr"] = np.where(
    molecule["market_2024"] > 0,
    (
        molecule["market_2026"]
        /
        molecule["market_2024"]
    ) ** 0.5 - 1,
    np.nan
)

molecule["real_growth"] = np.where(
    molecule["real_2025"] > 0,
    molecule["real_2026"]
    / molecule["real_2025"]
    - 1,
    np.nan
)

molecule["volume_growth"] = np.where(
    molecule["volume_2025"] > 0,
    molecule["volume_2026"]
    / molecule["volume_2025"]
    - 1,
    np.nan
)


# =========================================================
# CIPLA MOLECULE PERFORMANCE
# =========================================================

cipla = df[
    df["COMPANY"]
    .astype(str)
    .str.contains(
        "CIPLA",
        case=False,
        na=False
    )
]

cipla_molecule = (
    cipla.groupby(
        [
            "CARDIAC SUB SEGMENTS",
            "MOLECULE_DESC"
        ],
        dropna=False
    )
    .agg(
        cipla_2025=("MAT FEB'25", "sum"),
        cipla_2026=("MAT FEB'26", "sum")
    )
    .reset_index()
)

molecule = molecule.merge(
    cipla_molecule,
    on=[
        "CARDIAC SUB SEGMENTS",
        "MOLECULE_DESC"
    ],
    how="left"
)

molecule[
    ["cipla_2025", "cipla_2026"]
] = molecule[
    ["cipla_2025", "cipla_2026"]
].fillna(0)


# =========================================================
# CIPLA SHARE
# =========================================================

molecule["cipla_share"] = (
    molecule["cipla_2026"]
    /
    molecule["market_2026"]
)


# =========================================================
# MOLECULE RANK WITHIN EACH SUB-SEGMENT
# =========================================================

molecule["molecule_rank"] = (
    molecule
    .groupby("CARDIAC SUB SEGMENTS")["market_2026"]
    .rank(
        ascending=False,
        method="first"
    )
)


# =========================================================
# SAVE
# =========================================================

molecule = molecule.sort_values(
    [
        "CARDIAC SUB SEGMENTS",
        "market_2026"
    ],
    ascending=[True, False]
)

molecule.to_excel(
    "outputs/molecule_deepdive.xlsx",
    index=False
)


# =========================================================
# DISPLAY TOP 5 MOLECULES IN EACH SUB-SEGMENT
# =========================================================

pd.set_option(
    "display.max_columns",
    None
)

pd.set_option(
    "display.width",
    250
)

pd.set_option(
    "display.float_format",
    lambda x: f"{x:,.2f}"
)

print("\n")
print("=" * 120)
print("TOP MOLECULES WITHIN TOP 5 OPPORTUNITIES")
print("=" * 120)

for segment in top5:

    print("\n")
    print("-" * 100)
    print(segment)
    print("-" * 100)

    result = molecule[
        molecule["CARDIAC SUB SEGMENTS"] == segment
    ].head(5)

    print(
        result[
            [
                "MOLECULE_DESC",
                "market_2026",
                "growth",
                "cagr",
                "real_growth",
                "volume_growth",
                "companies",
                "cipla_share"
            ]
        ].to_string(index=False)
    )


print("\n")
print("=" * 120)
print("SAVED")
print("=" * 120)

print(
    "outputs/molecule_deepdive.xlsx"
)