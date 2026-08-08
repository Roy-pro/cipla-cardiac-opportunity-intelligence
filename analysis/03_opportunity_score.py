import pandas as pd
import numpy as np

# =========================================================
# 1. LOAD DATA
# =========================================================

df = pd.read_excel(
    "outputs/subsegment_analysis.xlsx"
)

# Remove unclassified segment
df = df[
    df["CARDIAC SUB SEGMENTS"].notna()
    & (df["CARDIAC SUB SEGMENTS"].astype(str).str.strip() != "-")
].copy()


# =========================================================
# 2. HELPER: PERCENTILE SCORE
# =========================================================

def percentile_score(series, higher_is_better=True):

    score = series.rank(
        pct=True,
        method="average"
    ) * 100

    if not higher_is_better:
        score = 100 - score

    return score


# =========================================================
# 3. MARKET ATTRACTIVENESS
# =========================================================

df["market_score"] = percentile_score(
    df["market_2026"]
)


# =========================================================
# 4. GROWTH
# =========================================================

df["growth_raw"] = (
    0.5 * df["growth_25_26"]
    +
    0.5 * df["cagr_24_26"]
)

df["growth_score"] = percentile_score(
    df["growth_raw"]
)


# =========================================================
# 5. DEMAND MOMENTUM
# =========================================================

df["momentum_raw"] = (
    0.5 * df["real_growth_25_26"]
    +
    0.5 * df["volume_growth_25_26"]
)

df["momentum_score"] = percentile_score(
    df["momentum_raw"]
)


# =========================================================
# 6. COMPETITIVE ATTRACTIVENESS
# =========================================================

df["competition_score"] = percentile_score(
    df["HHI"],
    higher_is_better=False
)


# =========================================================
# 7. CIPLA RIGHT-TO-WIN
# =========================================================

# ---------------------------------------------------------
# 7A. Existing Cipla presence
# ---------------------------------------------------------

share_score = percentile_score(
    df["cipla_share_2026"]
)


# ---------------------------------------------------------
# 7B. Cipla growth relative to market
# ---------------------------------------------------------

# For zero-Cipla segments, growth gap is undefined.
# We will treat these as NEW ENTRY opportunities rather
# than penalising them.

growth_gap = df["growth_gap"].copy()

# Replace missing values with the median of valid values
growth_gap_filled = growth_gap.fillna(
    growth_gap.median()
)

growth_gap_score = percentile_score(
    growth_gap_filled
)


# ---------------------------------------------------------
# 7C. Whitespace
# ---------------------------------------------------------

# Lower current share = more whitespace

df["whitespace_score"] = (
    100
    -
    df["cipla_share_2026"].rank(
        pct=True,
        method="average"
    ) * 100
)


# ---------------------------------------------------------
# 7D. Right-to-win score
# ---------------------------------------------------------

df["right_to_win_score"] = (
    0.30 * share_score
    +
    0.30 * growth_gap_score
    +
    0.40 * df["whitespace_score"]
)


# =========================================================
# 8. RAW OPPORTUNITY SCORE
# =========================================================

df["raw_opportunity_score"] = (

    0.25 * df["market_score"]

    +
    0.25 * df["growth_score"]

    +
    0.15 * df["momentum_score"]

    +
    0.15 * df["competition_score"]

    +
    0.20 * df["right_to_win_score"]
)


# =========================================================
# 9. MARKET RELEVANCE ADJUSTMENT
# =========================================================

# We don't want tiny markets to dominate solely because
# their growth rate is high.

total_market = df["market_2026"].sum()

df["market_share_of_cardiac"] = (
    df["market_2026"] / total_market
)

# Market relevance factor.
#
# sqrt() gives some reward to smaller markets while
# preventing extremely small markets from dominating.

df["market_relevance_factor"] = (
    np.sqrt(
        df["market_share_of_cardiac"]
        /
        df["market_share_of_cardiac"].max()
    )
)

# Scale factor so scores remain interpretable.
# Large markets receive a factor near 1.
# Smaller markets receive a lower factor.

df["final_opportunity_score"] = (
    df["raw_opportunity_score"]
    *
    (
        0.70
        +
        0.30 * df["market_relevance_factor"]
    )
)


# =========================================================
# 10. RANK
# =========================================================

df = df.sort_values(
    "final_opportunity_score",
    ascending=False
).reset_index(drop=True)

df["rank"] = df.index + 1


# =========================================================
# 11. PRIORITY
# =========================================================

def classify(score):

    if score >= 70:
        return "PRIORITIZE"

    elif score >= 55:
        return "SELECTIVE"

    else:
        return "WATCH / AVOID"


df["priority"] = (
    df["final_opportunity_score"]
    .apply(classify)
)


# =========================================================
# 12. OUTPUT COLUMNS
# =========================================================

output_columns = [

    "rank",

    "CARDIAC SUB SEGMENTS",

    "priority",

    "market_2026",

    "market_share_of_cardiac",

    "growth_25_26",

    "cagr_24_26",

    "real_growth_25_26",

    "volume_growth_25_26",

    "companies",

    "top3_share",

    "HHI",

    "cipla_share_2026",

    "cipla_growth_25_26",

    "growth_gap",

    "market_score",

    "growth_score",

    "momentum_score",

    "competition_score",

    "right_to_win_score",

    "raw_opportunity_score",

    "market_relevance_factor",

    "final_opportunity_score"
]

final = df[output_columns]


# =========================================================
# 13. SAVE
# =========================================================

final.to_excel(
    "outputs/opportunity_ranking_v2.xlsx",
    index=False
)


# =========================================================
# 14. DISPLAY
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
print("CIPLA CARDIAC OPPORTUNITY RANKING — V2")
print("=" * 120)

print(
    final[
        [
            "rank",
            "CARDIAC SUB SEGMENTS",
            "priority",
            "market_2026",
            "market_share_of_cardiac",
            "growth_25_26",
            "cipla_share_2026",
            "final_opportunity_score"
        ]
    ].to_string(index=False)
)


print("\n")
print("=" * 120)
print("TOP 5 OPPORTUNITIES")
print("=" * 120)

print(
    final.head(5).to_string(index=False)
)


print("\n")
print("=" * 120)
print("SAVED")
print("=" * 120)

print(
    "outputs/opportunity_ranking_v2.xlsx"
)