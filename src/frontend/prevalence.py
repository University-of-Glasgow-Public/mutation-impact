import textwrap
import traceback

import pandas as pd
import plotly.express as px
import streamlit as st

from frontend.api_client import search_mutations
from mutation_impact import constants
from mutation_impact.api.models.mutation_search_request import MutationSearchRequest


def run_search(request: MutationSearchRequest):

    return search_mutations(request)


def show_distribution(
    title: str,
    distribution: dict,
):

    if not distribution:
        st.info(f"No data available for {title}")
        return

    df = pd.DataFrame(
        distribution.items(),
        columns=["Value", "Count"],
    )

    df["Value"] = df["Value"].apply(
        lambda x: "<br>".join(textwrap.wrap(str(x), width=30))
    )

    if len(df) > 10:
        top_n = st.slider(
            f"Number of {title.lower()} to display",
            min_value=5,
            max_value=len(df),
            value=min(10, len(df)),
            key=f"slider_{title}",
        )
        df = df.head(top_n)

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
        xaxis_range=[0, df["Count"].max() * 1.25],
        yaxis_title=None,
        yaxis={
            "type": "category",
            "categoryorder": "array",
            "categoryarray": df["Value"].tolist()[::-1],
            "automargin": False,
        },
        height=max(400, len(df) * 30),
        margin=dict(l=180, r=80, t=50, b=40),
        dragmode=False,
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displaylogo": False,
            "scrollZoom": False,
            "modeBarButtonsToRemove": [
                "pan2d",
                "zoom2d",
                "zoomIn2d",
                "zoomOut2d",
                "autoScale2d",
                "resetScale2d",
                "select2d",
                "lasso2d",
            ],
            "displayModeBar": True,
            "toImageButtonOptions": {
                "format": "png",
                "filename": "mutation_distribution",
                "scale": 2,
            },
        },
    )


st.title("GENIE Mutation Prevalence")

st.write("Find the prevalence of mutations in the GENIE v20.0 dataset.")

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
            constants.UNSPECIFIED,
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
            protpos=protpos or None,
            consequence=(None if consequence == constants.UNSPECIFIED else consequence),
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
    )

    show_distribution(
        "Coding DNA changes",
        summary["hgvsc"],
    )

    show_distribution(
        "Oncotree Codes",
        summary["oncotree_code"],
    )

    show_distribution(
        "Cancer Types",
        summary["cancer_type"],
    )
