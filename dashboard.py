import os
import time

import pandas as pd
import plotly.express as px
import requests
import streamlit as st


st.set_page_config(
    page_title="Real-Time Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://localhost:8000",
).rstrip("/")


@st.cache_data(ttl=10)
def fetch_summary():
    response = requests.get(
        f"{API_BASE_URL}/api/v1/analytics/summary",
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


@st.cache_data(ttl=10)
def fetch_events():
    response = requests.get(
        f"{API_BASE_URL}/api/v1/analytics/events?limit=1000",
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


st.title("📊 Real-Time Data Analytics Platform")
st.caption(
    "Live event ingestion, processing, analytics "
    "and intelligent monitoring"
)

st.sidebar.header("Dashboard Settings")

refresh_interval = st.sidebar.selectbox(
    "Automatic refresh interval",
    [10, 30, 60],
    index=1,
)

if st.sidebar.button("🔄 Refresh Now", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

st.sidebar.caption(
    f"Dashboard refresh interval: {refresh_interval} seconds"
)

try:
    summary = fetch_summary()
    event_response = fetch_events()

    events = (
        event_response.get("events", [])
        if isinstance(event_response, dict)
        else event_response
    )

    df = pd.DataFrame(events)

    st.success("Connected to Analytics API")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Events",
        f'{summary.get("total_events", 0):,}',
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
        f'{summary.get("unique_sources", 0):,}',
    )

    st.divider()

    st.subheader("Event Analytics")

    if not df.empty:

        if "timestamp" in df.columns:
            df["timestamp"] = pd.to_datetime(
                df["timestamp"],
                errors="coerce",
                utc=True,
            )

        if "value" in df.columns:
            df["value"] = pd.to_numeric(
                df["value"],
                errors="coerce",
            )

        st.sidebar.subheader("Event Filters")

        filtered_df = df.copy()

        if "category" in df.columns:
            categories = sorted(
                df["category"].dropna().astype(str).unique()
            )

            selected_categories = st.sidebar.multiselect(
                "Select Categories",
                categories,
                default=categories,
            )

            filtered_df = filtered_df[
                filtered_df["category"].astype(str).isin(
                    selected_categories
                )
            ]

        if "event_type" in df.columns:
            event_types = sorted(
                df["event_type"].dropna().astype(str).unique()
            )

            selected_types = st.sidebar.multiselect(
                "Select Event Types",
                event_types,
                default=event_types,
            )

            filtered_df = filtered_df[
                filtered_df["event_type"].astype(str).isin(
                    selected_types
                )
            ]

        if filtered_df.empty:
            st.warning("No events match the selected filters.")

        else:
            left, right = st.columns(2)

            with left:
                st.markdown("**Events by Category**")

                if "category" in filtered_df.columns:
                    category_counts = (
                        filtered_df["category"]
                        .value_counts()
                        .rename_axis("category")
                        .reset_index(name="count")
                    )

                    fig = px.pie(
                        category_counts,
                        names="category",
                        values="count",
                        hole=0.45,
                        title="Category Distribution",
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True,
                    )

            with right:
                st.markdown("**Events by Type**")

                if "event_type" in filtered_df.columns:
                    type_counts = (
                        filtered_df["event_type"]
                        .value_counts()
                        .rename_axis("event_type")
                        .reset_index(name="count")
                    )

                    fig = px.bar(
                        type_counts,
                        x="event_type",
                        y="count",
                        title="Event Type Distribution",
                        labels={
                            "event_type": "Event Type",
                            "count": "Number of Events",
                        },
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True,
                    )

            st.divider()

            if (
                "timestamp" in filtered_df.columns
                and "value" in filtered_df.columns
            ):
                st.subheader("Event Value Trend")

                trend_df = filtered_df.dropna(
                    subset=["timestamp", "value"]
                ).sort_values("timestamp")

                if not trend_df.empty:
                    fig = px.line(
                        trend_df,
                        x="timestamp",
                        y="value",
                        color="category"
                        if "category" in trend_df.columns
                        else None,
                        markers=True,
                        title="Event Values Over Time",
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True,
                    )

            st.divider()

            st.subheader("Recent Events")

            display_df = filtered_df.copy()

            if "timestamp" in display_df.columns:
                display_df = display_df.sort_values(
                    "timestamp",
                    ascending=False,
                    na_position="last",
                )

            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True,
            )

            st.caption(
                f"Showing {len(display_df):,} matching events"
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

except (ValueError, TypeError, KeyError) as exc:
    st.error("Unable to process analytics response.")
    st.caption(str(exc))


time.sleep(refresh_interval)
st.rerun()
