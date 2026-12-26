import os

import pandas as pd
import plotly.express as px
import requests
import streamlit as st


st.set_page_config(
    page_title="Real-Time Analytics Dashboard",
    page_icon="📊",
    layout="wide",
)

API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://localhost:8000",
)

st.title("📊 Real-Time Data Analytics Platform")
st.caption("Live event analytics and intelligent monitoring dashboard")

st.sidebar.header("Dashboard Settings")

refresh_interval = st.sidebar.selectbox(
    "Refresh interval",
    [10, 30, 60],
    index=1,
)

if st.sidebar.button("🔄 Refresh Dashboard"):
    st.rerun()


@st.cache_data(ttl=30)
def fetch_summary():
    response = requests.get(
        f"{API_BASE_URL}/api/v1/analytics/summary",
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


@st.cache_data(ttl=30)
def fetch_events():
    response = requests.get(
        f"{API_BASE_URL}/api/v1/analytics/events",
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


try:
    summary = fetch_summary()
    events = fetch_events()

    st.success("Connected to Analytics API")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Events",
        summary.get("total_events", 0),
    )

    col2.metric(
        "Total Value",
        f'{summary.get("total_value", 0):,.2f}',
    )

    col3.metric(
        "Average Value",
        f'{summary.get("average_value", 0):,.2f}',
    )

    col4.metric(
        "Unique Sources",
        summary.get("unique_sources", 0),
    )

    st.divider()

    st.subheader("Event Analytics")

    if isinstance(events, dict):
        events = events.get("events", [])

    if events:
        df = pd.DataFrame(events)

        left, right = st.columns(2)

        with left:
            st.markdown("**Events by Category**")

            if "category" in df.columns:
                category_counts = (
                    df["category"]
                    .value_counts()
                    .reset_index()
                )
                category_counts.columns = [
                    "category",
                    "count",
                ]

                fig = px.pie(
                    category_counts,
                    names="category",
                    values="count",
                    hole=0.4,
                    title="Category Distribution",
                )
                st.plotly_chart(
                    fig,
                    use_container_width=True,
                )

        with right:
            st.markdown("**Events by Type**")

            if "event_type" in df.columns:
                type_counts = (
                    df["event_type"]
                    .value_counts()
                    .reset_index()
                )
                type_counts.columns = [
                    "event_type",
                    "count",
                ]

                fig = px.bar(
                    type_counts,
                    x="event_type",
                    y="count",
                    title="Event Type Distribution",
                )
                st.plotly_chart(
                    fig,
                    use_container_width=True,
                )

        st.divider()

        st.subheader("Recent Events")

        if "timestamp" in df.columns:
            df["timestamp"] = pd.to_datetime(
                df["timestamp"],
                errors="coerce",
            )
            df = df.sort_values(
                "timestamp",
                ascending=False,
            )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )

    else:
        st.info(
            "No events available yet. "
            "Generate events to populate the dashboard."
        )

except requests.exceptions.RequestException as exc:
    st.error(
        "Unable to connect to Analytics API. "
        "Please check whether the API service is running."
    )
    st.caption(str(exc))

except (ValueError, TypeError) as exc:
    st.error("Unable to process analytics response.")
    st.caption(str(exc))
