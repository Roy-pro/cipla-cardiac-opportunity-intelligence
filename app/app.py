import streamlit as st
import pandas as pd
import os

# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="Cipla Cardiac Opportunity Intelligence",
    page_icon="💊",
    layout="wide"
)


# =========================================================
# PATHS
# =========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data_app")


# =========================================================
# LOAD DATA
# =========================================================

ranking = pd.read_excel(
    os.path.join(
        DATA_DIR,
        "opportunity_ranking_v2.xlsx"
    )
)

subsegment = pd.read_excel(
    os.path.join(
        DATA_DIR,
        "subsegment_analysis.xlsx"
    )
)

molecule = pd.read_excel(
    os.path.join(
        DATA_DIR,
        "molecule_deepdive.xlsx"
    )
)


# =========================================================
# HEADER
# =========================================================

st.title("Cipla Cardiac Opportunity Intelligence")

st.markdown(
    """
    **AI-powered opportunity prioritization for Cipla's cardiac portfolio**
    
    The engine combines internal market performance, growth,
    competitive structure, Cipla's position and external market signals
    to identify where Cipla should play and where it can win.
    """
)


# =========================================================
# KEY METRICS
# =========================================================

# Use only valid cardiac sub-segments
valid_subsegment = subsegment[
    subsegment["CARDIAC SUB SEGMENTS"].notna()
    & (
        subsegment["CARDIAC SUB SEGMENTS"]
        .astype(str)
        .str.strip()
        != "-"
    )
].copy()

total_market = valid_subsegment["market_2026"].sum()

avg_growth = valid_subsegment[
    "growth_25_26"
].mean()

num_segments = len(valid_subsegment)


col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Market Analysed",
        f"₹{total_market:,.0f} Cr"
    )

with col2:
    st.metric(
        "Sub-segments",
        num_segments
    )

with col3:
    st.metric(
        "Average YoY Growth",
        f"{avg_growth * 100:.1f}%"
    )

with col4:
    st.metric(
        "SKUs Analysed",
        "7,452"
    )

# =========================================================
# OPPORTUNITY EXPLORER
# =========================================================

st.divider()

st.header("Opportunity Explorer")

selected_segment = st.selectbox(
    "Select a cardiac sub-segment",
    ranking["CARDIAC SUB SEGMENTS"].tolist()
)

selected = ranking[
    ranking["CARDIAC SUB SEGMENTS"] == selected_segment
].iloc[0]


# ---------------------------------------------------------
# KEY METRICS
# ---------------------------------------------------------

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.metric(
        "Market Size",
        f"₹{selected['market_2026']:,.0f} Cr"
    )

with c2:
    st.metric(
        "YoY Growth",
        f"{selected['growth_25_26'] * 100:.1f}%"
    )

with c3:
    st.metric(
        "Cipla Share",
        f"{selected['cipla_share_2026'] * 100:.1f}%"
    )

with c4:
    st.metric(
        "Opportunity Score",
        f"{selected['final_opportunity_score']:.1f}"
    )


# ---------------------------------------------------------
# DETAILED METRICS
# ---------------------------------------------------------

st.subheader(
    f"Why {selected_segment}?"
)

c1, c2, c3 = st.columns(3)

with c1:
    st.write(
        f"**2-Year CAGR:** "
        f"{selected['cagr_24_26'] * 100:.1f}%"
    )

    st.write(
        f"**Real Growth:** "
        f"{selected['real_growth_25_26'] * 100:.1f}%"
    )

with c2:
    st.write(
        f"**Volume Growth:** "
        f"{selected['volume_growth_25_26'] * 100:.1f}%"
    )

    st.write(
        f"**Companies:** "
        f"{selected['companies']:.0f}"
    )

with c3:
    st.write(
        f"**Top-3 Share:** "
        f"{selected['top3_share'] * 100:.1f}%"
    )

    st.write(
        f"**Cipla Growth:** "
        f"{selected['cipla_growth_25_26'] * 100:.1f}%"
    )


# ---------------------------------------------------------
# MOLECULES
# ---------------------------------------------------------

segment_molecules = molecule[
    molecule["CARDIAC SUB SEGMENTS"]
    == selected_segment
].copy()

if len(segment_molecules) > 0:

    st.subheader(
        "Top Molecules"
    )

    molecule_display = segment_molecules[
        [
            "MOLECULE_DESC",
            "market_2026",
            "growth",
            "cipla_share"
        ]
    ].head(5).copy()

    molecule_display.columns = [
        "Molecule",
        "Market (₹ Cr)",
        "Growth",
        "Cipla Share"
    ]

    molecule_display["Market (₹ Cr)"] = (
        molecule_display["Market (₹ Cr)"]
        .round(0)
    )

    molecule_display["Growth"] = (
        molecule_display["Growth"] * 100
    ).round(1).astype(str) + "%"

    molecule_display["Cipla Share"] = (
        molecule_display["Cipla Share"] * 100
    ).round(1).astype(str) + "%"

    st.dataframe(
        molecule_display,
        use_container_width=True,
        hide_index=True
    )

# =========================================================
# TOP OPPORTUNITIES
# =========================================================

st.subheader("Opportunity Ranking")

display_columns = [
    "rank",
    "CARDIAC SUB SEGMENTS",
    "priority",
    "market_2026",
    "growth_25_26",
    "cipla_share_2026",
    "final_opportunity_score"
]

display = ranking[
    display_columns
].copy()

display.columns = [
    "Rank",
    "Opportunity",
    "Priority",
    "Market (₹ Cr)",
    "YoY Growth",
    "Cipla Share",
    "Opportunity Score"
]

display["YoY Growth"] = (
    display["YoY Growth"] * 100
).round(1).astype(str) + "%"

display["Cipla Share"] = (
    display["Cipla Share"] * 100
).round(1).astype(str) + "%"

display["Market (₹ Cr)"] = (
    display["Market (₹ Cr)"]
    .round(0)
)

display["Opportunity Score"] = (
    display["Opportunity Score"]
    .round(1)
)

st.dataframe(
    display,
    use_container_width=True,
    hide_index=True
)

# =========================================================
# INTERNAL MARKET ANALYSIS
# =========================================================

st.divider()

st.header("Internal Market Analysis")

st.caption(
    "Internal market data identifies the highest-potential cardiac "
    "opportunities based on market size, growth, Cipla share and "
    "competitive whitespace."
)

internal_data = pd.DataFrame({
    "Opportunity": [
        "AHT Dual Comb.",
        "Statins Comb.",
        "Oth. Lipid Red."
    ],
    "Market (₹ Cr)": [5280, 4154, 723],
    "YoY Growth": ["12.6%", "17.4%", "45.6%"],
    "Cipla Share": ["3.2%", "1.4%", "~0%"],
    "Opportunity Score": [67.9, 73.4, 52.3]
})

st.dataframe(
    internal_data,
    use_container_width=True,
    hide_index=True
)

st.markdown(
    """
    **Internal signal**: Statins Comb. has the strongest overall opportunity score; AHT Dual Comb. combines the largest market with meaningful whitespace; Oth. Lipid Red. has exceptional growth but higher entry risk.
    """
)

# =========================================================
# TOP 3
# =========================================================

st.subheader("Strategic Priorities")

top3 = [
    "AHT Dual Comb.",
    "Statins Comb.",
    "Oth. Lipid Red."
]

for i, opportunity in enumerate(
    top3,
    start=1
):

    row = ranking[
        ranking[
            "CARDIAC SUB SEGMENTS"
        ] == opportunity
    ]

    if len(row) == 0:
        continue

    row = row.iloc[0]

    if opportunity == "AHT Dual Comb.":
        action = "SCALE"
        rationale = (
            "Large market with sustained growth, "
            "relatively fragmented competition and "
            "significant Cipla whitespace."
        )

    elif opportunity == "Statins Comb.":
        action = "ACCELERATE"
        rationale = (
            "Large, fast-growing combination market "
            "supported by increasing intensity of "
            "lipid-lowering treatment."
        )

    else:
        action = "FUTURE BET"
        rationale = (
            "Rapidly emerging lipid therapies create "
            "future potential, but high concentration "
            "and zero current Cipla share increase entry risk."
        )

    with st.container(border=True):

        c1, c2, c3 = st.columns(
            [1, 2, 5]
        )

        with c1:
            st.markdown(
                f"## #{i}"
            )

        with c2:
            st.markdown(
                f"### {opportunity}"
            )

            st.markdown(
                f"**{action}**"
            )

        with c3:
            st.write(rationale)

            st.write(
                f"Market: ₹{row['market_2026']:,.0f} Cr  |  "
                f"Growth: {row['growth_25_26'] * 100:.1f}%  |  "
                f"Cipla share: {row['cipla_share_2026'] * 100:.1f}%"
            )


# =========================================================
# EXTERNAL VALIDATION
# =========================================================

st.divider()

st.header("External Market Validation")

st.caption(
    "External signals are used to validate whether internal market "
    "patterns are supported by broader therapy and regulatory trends."
)

validation = {
    "AHT Dual Comb.": {
        "signal": "WHO guidance supports dual therapy and single-pill combinations for hypertension.",
        "implication": "Supports sustained demand for combination antihypertensive therapy.",
        "source": "WHO — Guideline for the pharmacological treatment of hypertension in adults"
    },

    "Statins Comb.": {
        "signal": "ESC/EAS 2025 reinforces intensified lipid lowering and combination therapy.",
        "implication": "Supports continued growth in combination lipid-lowering treatment.",
        "source": "ESC/EAS — 2025 Focused Update of Dyslipidaemia Guidelines"
    },

    "Oth. Lipid Red.": {
        "signal": "CDSCO records saroglitazar's lipid-related indication and regulatory documentation for inclisiran; ESC/EAS 2025 reflects a broader evolving lipid-lowering landscape.",
        "implication": "Supports a future opportunity, but Cipla's near-zero share makes entry higher risk.",
        "source": "CDSCO + ESC/EAS"
    }
}

for segment in [
    "AHT Dual Comb.",
    "Statins Comb.",
    "Oth. Lipid Red."
]:

    signal = validation[segment]

    with st.expander(segment):

        st.markdown(
            f"**External signal**  \n"
            f"{signal['signal']}"
        )

        st.markdown(
            f"**Strategic implication**  \n"
            f"{signal['implication']}"
        )

        st.caption(
            f"Source: {signal['source']}"
        )

# =========================================================
# AI OPPORTUNITY ASSISTANT
# =========================================================

st.divider()

st.header("Ask Cipla Opportunity Intelligence")

st.caption(
    "Ask questions about market attractiveness, Cipla's position, "
    "competitive whitespace and strategic priorities."
)

question = st.text_input(
    "Ask a question",
    placeholder="e.g. Which opportunity should Cipla prioritize?"
)

if question:

    q = question.lower().strip()

    # -----------------------------------------------------
    # OTHER LIPID REDUCTION
    # -----------------------------------------------------

    if (
        "oth. lipid" in q
        or "other lipid" in q
        or "oth lipid" in q
        or "lipid reduction" in q
    ):

        response = """
### Recommendation: Oth. Lipid Red.

Oth. Lipid Red. is a **high-growth but higher-risk opportunity**.

- **Market:** ₹723 Cr
- **YoY growth:** 45.6%
- **Cipla share:** ~0%
- **2-Year CAGR:** 65.6%
- **Volume growth:** 23.6%

The segment is growing exceptionally quickly, but Cipla currently has virtually no presence.

Therefore, the segment should not automatically become the immediate priority.

**Recommended action: FUTURE BET**

Cipla should monitor the segment, identify attractive molecules and assess entry economics before committing significant resources.
"""

    # -----------------------------------------------------
    # AHT DUAL COMBINATION
    # -----------------------------------------------------

    elif (
        "aht" in q
        or "dual comb" in q
        or "dual combination" in q
        or "hypertension" in q
    ):

        response = """
### Recommendation: AHT Dual Comb.

AHT Dual Comb. is a strong **scale opportunity** for Cipla.

- **Market:** ₹5,280 Cr
- **YoY growth:** 12.6%
- **Cipla share:** 3.2%
- **Volume growth:** 3.8%
- **Companies:** 202
- **Top-3 share:** 34.6%
- **Opportunity score:** 67.9

The combination of a large market, sustained growth and relatively fragmented competition indicates meaningful whitespace.

**Recommended action: SCALE**

Cipla should strengthen its existing presence while selectively expanding across high-potential molecule combinations where its current share is low.
"""

    # -----------------------------------------------------
    # STATINS COMBINATION
    # -----------------------------------------------------

    elif (
        "statin" in q
        or "statins" in q
    ):

        response = """
### Recommendation: Statins Comb.

Statins Comb. is the strongest opportunity according to the opportunity scoring model.

- **Market:** ₹4,154 Cr
- **YoY growth:** 17.4%
- **Cipla share:** 1.4%
- **Volume growth:** 7.6%
- **Companies:** 155
- **Opportunity score:** 73.4

The segment combines strong market growth with a relatively low Cipla share, creating significant whitespace.

**Recommended action: ACCELERATE**

Cipla should identify high-growth combinations where it can leverage its existing capabilities and increase penetration.
"""

    # -----------------------------------------------------
    # PRIORITY / COMPARISON
    # -----------------------------------------------------

    elif (
        "priorit" in q
        or "which opportunity" in q
        or "which segment" in q
        or "compare" in q
        or "best opportunity" in q
    ):

        response = """
### Strategic Recommendation

The analysis suggests a **three-horizon strategy**:

**1. SCALE — AHT Dual Comb.**

₹5,280 Cr market | 12.6% growth | 3.2% Cipla share

Large market with sustained growth, fragmented competition and significant whitespace.

**2. ACCELERATE — Statins Comb.**

₹4,154 Cr market | 17.4% growth | 1.4% Cipla share

Fast-growing market where Cipla has substantial room to increase penetration.

**3. FUTURE BET — Oth. Lipid Red.**

₹723 Cr market | 45.6% growth | ~0% Cipla share

Exceptional growth, but limited current Cipla presence makes this a higher-risk opportunity.

### Bottom line

Cipla should **scale AHT Dual Comb., accelerate Statins Comb., and selectively explore Oth. Lipid Red.**
"""

    # -----------------------------------------------------
    # DEFAULT RESPONSE
    # -----------------------------------------------------

    else:

        response = """
### Opportunity Intelligence

I can help analyse:

- Which segment Cipla should prioritize
- AHT Dual Comb.
- Statins Comb.
- Oth. Lipid Red.
- Market size and growth
- Cipla's market share
- Competitive fragmentation
- Strategic priorities

Try asking:

**"Which opportunity should Cipla prioritize?"**
"""

    st.markdown(response)

# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "Cipla Cardiac Opportunity Intelligence | "
    "Ascend Season 4"
)
