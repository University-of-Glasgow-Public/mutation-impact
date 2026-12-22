import traceback

import pandas as pd
import plotly.express as px
import streamlit as st

from frontend.api_client import search_hotspots
from mutation_impact import constants
from mutation_impact.api.models.mutation_search_request import MutationSearchRequest


def run_hotspot_search(request: MutationSearchRequest):

    return search_hotspots(request)


st.header("Mutation Hotspots")
st.write("Plot the genomic distribution of mutations in the GENIE v20.0 dataset.")

with st.form("hotspot_form"):

    hotspot_gene = st.text_input("Gene (Required)")
    hotspot_consequence = st.selectbox(
        "Consequence (Optional)",
        [
            constants.UNSPECIFIED,
            constants.INFRAME_DELETION_CONSEQUENCE,
            constants.INFRAME_INSERTION_CONSEQUENCE,
            constants.MISSENSE_CONSEQUENCE,
            constants.SPLICE_ACCEPTOR_CONSEQUENCE,
            constants.SPLICE_DONOR_CONSEQUENCE,
            constants.START_LOST_CONSEQUENCE,
        ],
        help=("Optional filter for mutation consequence."),
    )
    hotspot_oncotree = st.text_input(
        "OncoTree Code (optional)", help=("Optional filter for oncotree disease code.")
    )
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
                None
                if hotspot_consequence == constants.UNSPECIFIED
                else hotspot_consequence
            ),
        )
        try:
            st.session_state["hotspots"] = run_hotspot_search(request)
            st.session_state["hotspot_gene"] = request.gene

        except Exception as e:
            st.error(f"Search failed: {type(e).__name__}: {e}")
            st.code(traceback.format_exc())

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
            width=None,
            title=f"{st.session_state['hotspot_gene']} Mutation Hotspots",
            labels={
                "Codon": "Protein Position (Codon)",
                "Count": "Mutation Occurrences",
                "HGVSp": "Protein Change",
            },
        )
        fig.update_traces(width=0.8)

        fig.update_layout(
            barmode="stack",
            height=600,
            xaxis=dict(
                type="linear",
                range=[
                    codon_range[0] - 0.5,
                    codon_range[1] + 0.5,
                ],
                tickformat=",d",
                dtick=1 if codon_range[1] - codon_range[0] < 10 else None,
            ),
            yaxis=dict(
                autorange=True,
                rangemode="tozero",
                tickformat=",d",
                dtick=1 if filtered_df["Count"].sum() < 10 else None,
            ),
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
                "filename": "hotspots",
                "scale": 2,
            },
        },
    )
