
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px


st.set_page_config(
    page_title="TransitDNA",
    page_icon="🧬",
    layout="wide"
)


@st.cache_data
def load_data(file_path, modified_time):
    return pd.read_csv(
        file_path,
        dtype={"stop_id": str}
    )


file_path = (
    Path(__file__).resolve().parent
    / "data" / "processed"
    / "network_analysis.csv"
)

if not file_path.exists():
    st.error("Run main.py to generate the network data first.")
    st.stop()

data = load_data(file_path, file_path.stat().st_mtime)

st.title("🧬 TransitDNA")
st.caption("Decoding Perth's Public Transport Network")

# Sidebar

st.sidebar.header("Network Explorer")

metrics = {
    "Connectivity": "total_degree",
    "Network Importance": "pagerank",
    "Betweenness Centrality": "betweenness"
}

selected_metric = st.sidebar.selectbox(
    "Analysis metric",
    list(metrics.keys())
)

metric = metrics[selected_metric]

search = st.sidebar.text_input(
    "Search transport stops"
)

top_n = st.sidebar.slider(
    "Number of displayed stops",
    min_value=10,
    max_value=1000,
    value=200,
    step=10
)

# Filter results

filtered_data = data.copy()

if search:
    filtered_data = filtered_data[
        filtered_data["stop_name"].str.contains(
            search,
            case=False,
            na=False,
            regex=False
        )
    ]

if filtered_data.empty:
    st.warning("No matching stops found.")
    st.stop()

top_stops = filtered_data.nlargest(top_n, metric)

# Summary statistics

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Transport Stops",
    f"{len(data):,}"
)

col2.metric(
    "Directed Connections",
    f"{int(data['out_degree'].sum()):,}"
)

col3.metric(
    "Average Degree",
    f"{data['total_degree'].mean():.2f}"
)

col4.metric(
    "Maximum Degree",
    int(data["total_degree"].max())
)

st.divider()

# Interactive map

st.subheader("Network Explorer")

fig = px.scatter_map(
    top_stops,
    lat="latitude",
    lon="longitude",
    color=metric,
    hover_name="stop_name",
    hover_data={
        "stop_id": True,
        "total_degree": True,
        "pagerank": ":.6f",
        "betweenness": ":.6f",
        "latitude": False,
        "longitude": False
    },
    color_continuous_scale="Viridis",
    zoom=9,
    center={
        "lat": -31.9523,
        "lon": 115.8613
    },
    map_style="carto-darkmatter",
    height=650
)

fig.update_traces(marker={"size": 9})

fig.update_layout(
    margin=dict(l=0, r=0, t=0, b=0)
)

st.plotly_chart(fig, width="stretch")

# Transport stop rankings

st.subheader(f"Top 10 Stops — {selected_metric}")

ranking = filtered_data.nlargest(10, metric)

chart = px.bar(
    ranking,
    x=metric,
    y="stop_name",
    orientation="h",
    color=metric,
    color_continuous_scale="Viridis"
)

chart.update_layout(
    yaxis={"categoryorder": "total ascending"},
    xaxis_title=selected_metric,
    yaxis_title="Transport Stop",
    height=450
)

st.plotly_chart(chart, width="stretch")

# Detailed results

st.subheader("Transport Stop Data")

st.dataframe(
    filtered_data.sort_values(
        metric,
        ascending=False
    ),
    width="stretch",
    hide_index=True
)

st.caption(
    "Data source: Transperth GTFS. "
    "Preliminary structural network analysis. "
    "Metrics do not represent actual passenger demand."
)
