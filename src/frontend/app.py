import traceback

import pandas as pd
import plotly.express as px
import streamlit as st

from frontend.api_client import (
    search_hotspots,
    search_mutations,
)
from mutation_impact import constants
from mutation_impact.api.models.mutation_search_request import MutationSearchRequest

# from mutation_impact.services.mutation_service import (
#     get_mutation_hotspots,
#     search_mutations,
# )

UNSPECIFIED = "Unspecified"


# async def run_search(request: MutationSearchRequest):
#     await init_database()
#     return await search_mutations(request)


# async def run_hotspot_search(request: MutationSearchRequest):
#     await init_database()
#     return await get_mutation_hotspots(request)
def run_search(request: MutationSearchRequest):

    return search_mutations(request)


def run_hotspot_search(request: MutationSearchRequest):

    return search_hotspots(request)


def show_distribution(
    title: str,
    distribution: dict,
    use_slider: bool = False,
    horizontal: bool = False,
):

    if not distribution:
        st.info(f"No data available for {title}")
        return

    df = pd.DataFrame(
        distribution.items(),
        columns=["Value", "Count"],
    )
    # df = df.sort_values("Count", ascending=False)

    if use_slider and len(df) > 10:
        top_n = st.slider(
            f"Number of {title.lower()} to display",
            min_value=5,
            max_value=len(df),
            value=min(10, len(df)),
            key=f"slider_{title}",
        )
        df = df.head(top_n)

    if horizontal:
        fig = px.bar(
            df,
            x="Count",
            y="Value",
            orientation="h",
            title=title,
            text="Count",
        )
        fig.update_traces(
            textposition="outside",
            textangle=0,
            cliponaxis=False,
        )
        fig.update_layout(
            xaxis_title="Number of mutations",
            yaxis_title=None,
            yaxis={
                "type": "category",
                "categoryorder": "total ascending",
                "automargin": False,
            },
            height=max(400, len(df) * 30),
        )
        fig.update_xaxes(range=[0, df["Count"].max() * 1.25])
        fig.update_layout(
            margin=dict(l=100, r=80, t=50, b=40),
        )

    else:
        fig = px.bar(
            df,
            x="Value",
            y="Count",
            title=title,
            text="Count",
        )

        fig.update_layout(
            xaxis_title=None,
            yaxis_title="Number of mutations",
            xaxis={"type": "category"},
        )

    st.plotly_chart(fig, use_container_width=True)


st.title("GENIE Mutation Explorer")

st.write("Search for mutations in the GENIE dataset.")

with st.form("mutation_search"):

    gene = st.text_input("Gene (Required)")

    hgvs = st.text_input(
        "HGVS (Optional)",
        help=(
            "Enter a protein change for missense variants (e.g. p.G12D), or coding DNA "
            "change for inframe insertions (e.g. c.2313_2324dup) and splice variants "
            "(e.g. c.1555-2A>G)."
        ),
    )

    protpos = st.number_input(
        "Protein position (Optional)",
        min_value=0,
        value=None,
        step=1,
        help="Specify a numeric protein position for nonsense and frameshift variants.",
    )

    consequence = st.selectbox(
        "Consequence (Optional)",
        [
            UNSPECIFIED,
            constants.INFRAME_DELETION_CONSEQUENCE,
            constants.START_LOST_CONSEQUENCE,
        ],
        help=(
            "Only for inframe deletions and start lost variants "
            "(Additionally specify HGVSc for inframe deletions "
            "but not for start loss variants)."
        ),
    )

    submitted = st.form_submit_button("Search")


if submitted:

    if not gene.strip():
        st.error("Please enter a gene.")
        st.stop()

    with st.spinner("Searching mutations..."):

        request = MutationSearchRequest(
            gene=gene.strip().upper(),
            hgvs=hgvs.strip() or None,
            protpos=protpos,
            consequence=(None if consequence == UNSPECIFIED else consequence),
        )
        try:
            st.session_state["mutation_summary"] = run_search(request)

        except Exception as e:
            st.error(f"Search failed: {type(e).__name__}: {e}")
            st.code(traceback.format_exc())


if "mutation_summary" in st.session_state:
    summary = st.session_state["mutation_summary"]

    st.metric("Matching mutations", summary["total"])

    show_distribution(
        "Protein changes",
        summary["hgvsp"],
        use_slider=True,
        horizontal=True,
    )

    show_distribution(
        "Coding DNA changes",
        summary["hgvsc"],
        use_slider=True,
        horizontal=True,
    )

    show_distribution(
        "Oncotree Codes",
        summary["oncotree_code"],
        use_slider=True,
        horizontal=True,
    )


st.header("Mutation Hotspots")

with st.form("hotspot_form"):

    hotspot_gene = st.text_input("Gene (Required)")
    hotspot_consequence = st.text_input("Consequence (optional)")
    hotspot_oncotree = st.text_input("OncoTree Code (optional)")
    hotspot_submitted = st.form_submit_button("Plot Hotspots")


if hotspot_submitted:
    if not hotspot_gene.strip():
        st.error("Please enter a gene.")
        st.stop()

    with st.spinner("Searching hotspots..."):

        request = MutationSearchRequest(
            gene=hotspot_gene.strip().upper(),
            oncotree_code=hotspot_oncotree.strip().upper() or None,
            consequence=(
                None if hotspot_consequence == UNSPECIFIED else hotspot_consequence
            ),
        )
        try:
            st.session_state["hotspots"] = run_hotspot_search(request)
            st.session_state["hotspot_gene"] = request.gene

        except Exception as e:
            st.error(f"Search failed: {type(e).__name__}: {e}")
            st.code(traceback.format_exc())
    # try:
    #     st.session_state["hotspots"] = asyncio.run(
    #         run_hotspot_search(
    #             gene=hotspot_gene.strip().upper(),
    #             oncotree_code=hotspot_oncotree.strip().upper() or None,
    #             consequence=hotspot_consequence.strip() or None,
    #         )
    #     )

    #     st.session_state["hotspot_gene"] = hotspot_gene.strip().upper()

    # except Exception as e:
    #     st.session_state.pop("hotspots", None)
    #     st.error(f"Hotspot search failed: {type(e).__name__}: {e}")
    #     st.code(traceback.format_exc())

if "hotspots" in st.session_state:

    hotspots = st.session_state["hotspots"]

    if not hotspots:
        st.info("No matching mutations found.")

    else:
        rows = []

        for codon, changes in hotspots.items():
            for hgvsp, count in changes.items():
                rows.append(
                    {
                        "Codon": codon,
                        "HGVSp": hgvsp,
                        "Count": count,
                    }
                )

        df = pd.DataFrame(rows)
        df["Codon"] = df["Codon"].astype(int)

        st.metric(
            "Total mutation occurrences",
            f"{df['Count'].sum():,}",
        )

        min_codon = int(df["Codon"].min())
        max_codon = int(df["Codon"].max())

        if min_codon < max_codon:
            codon_range = st.slider(
                "Codon range",
                min_value=min_codon,
                max_value=max_codon,
                value=(min_codon, max_codon),
                key="hotspot_codon_range",
            )
        else:
            codon_range = (min_codon, max_codon)

        filtered_df = df[df["Codon"].between(*codon_range)]

        st.metric(
            "Mutations in selected region",
            f"{filtered_df['Count'].sum():,}",
        )

        fig = px.bar(
            filtered_df,
            x="Codon",
            y="Count",
            color="HGVSp",
            title=f"{st.session_state['hotspot_gene']} Mutation Hotspots",
            labels={
                "Codon": "Protein Position (Codon)",
                "Count": "Mutation Occurrences",
                "HGVSp": "Protein Change",
            },
        )

        fig.update_layout(
            barmode="stack",
            height=600,
            xaxis=dict(
                type="linear",
                range=[
                    codon_range[0] - 0.5,
                    codon_range[1] + 0.5,
                ],
            ),
            yaxis=dict(
                autorange=True,
                rangemode="tozero",
            ),
        )

        st.plotly_chart(fig, use_container_width=True)
