
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Chicago Crash Dashboard",
    layout="wide"
)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data():

    file_path = Path(__file__).resolve().parents[1] / "data" / "combined_crashes.csv"

    df = pd.read_csv(file_path)

    df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")

    numeric_columns = [
        "injuries_total",
        "injuries_fatal",
        "injuries_incapacitating",
        "injuries_non_incapacitating",
        "injuries_reported_not_evident",
        "injuries_no_indication",
        "injuries_unknown",
        "num_units",
        "latitude",
        "longitude",
        "crash_hour",
        "crash_month",
        "posted_speed_limit"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    return df


df = load_data()

# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("Chicago Crash Dashboard")

page = st.sidebar.radio(
    "Navigation",
    [
        "Crash Overview",
        "Crash Locations",
        "Injuries & Severity",
        "Conditions & Causes",
        "Time Analysis",
        "Roadway & Work Zones"
    ]
)

# --------------------------------------------------
# CRASH OVERVIEW
# --------------------------------------------------

if page == "Crash Overview":

    st.title("Chicago Traffic Crash Overview")

    st.write(
        "Explore traffic crash patterns and statistics "
        "across Chicago."
    )

    # ----------------------------------------------
    # FILTERS
    # ----------------------------------------------

    st.sidebar.subheader("Dashboard Filters")

    # Date filter

    min_date = df["crash_date"].min().date()
    max_date = df["crash_date"].max().date()

    date_range = st.sidebar.date_input(
        "Select Crash Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    # Crash type filter

    crash_type_options = sorted(
        df["first_crash_type"].dropna().unique().tolist()
    )

    selected_crash_type = st.sidebar.selectbox(
        "Select Crash Type",
        ["All Crash Types"] + crash_type_options
    )

    # Weather condition filter

    weather_options = sorted(
        df["weather_condition"].dropna().unique().tolist()
    )

    selected_weather = st.sidebar.selectbox(
        "Select Weather Condition",
        ["All Weather Conditions"] + weather_options
    )

    # ----------------------------------------------
    # APPLY FILTERS
    # ----------------------------------------------

    filtered_df = df.copy()

    if len(date_range) == 2:

        start_date, end_date = date_range

        filtered_df = filtered_df[
            (filtered_df["crash_date"].dt.date >= start_date) &
            (filtered_df["crash_date"].dt.date <= end_date)
        ]

    if selected_crash_type != "All Crash Types":

        filtered_df = filtered_df[
            filtered_df["first_crash_type"] == selected_crash_type
        ]

    if selected_weather != "All Weather Conditions":

        filtered_df = filtered_df[
            filtered_df["weather_condition"] == selected_weather
        ]

    # ----------------------------------------------
    # KEY PERFORMANCE INDICATORS
    # ----------------------------------------------

    total_crashes = len(filtered_df)

    fatal_crashes = (
        filtered_df["injuries_fatal"].fillna(0) > 0
    ).sum()

    total_injuries = filtered_df["injuries_total"].sum()

    average_units = filtered_df["num_units"].mean()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Crashes", f"{total_crashes:,}")

    col2.metric(
        "Crashes with Reported Fatal Injuries",
        f"{fatal_crashes:,}"
    )

    col3.metric("Reported Injuries", f"{total_injuries:,.0f}")

    col4.metric(
        "Average Vehicles per Crash",
        f"{average_units:.2f}" if pd.notna(average_units) else "N/A"
    )

    st.divider()

    # ----------------------------------------------
    # MONTHLY CRASH TRENDS
    # ----------------------------------------------

    st.subheader("Monthly Crash Trends")

    monthly_crashes = (
        filtered_df
        .set_index("crash_date")
        .resample("MS")
        .size()
        .reset_index(name="Number of Crashes")
    )

    if not monthly_crashes.empty:

        fig_trend = px.line(
            monthly_crashes,
            x="crash_date",
            y="Number of Crashes",
            markers=True,
            title="Number of Crashes per Month",
            labels={
                "crash_date": "Month",
                "Number of Crashes": "Number of Crashes"
            }
        )

        st.plotly_chart(fig_trend, width="stretch")

    else:
        st.info("No crashes found for the selected filters.")

    # ----------------------------------------------
    # MOST COMMON CRASH TYPES
    # ----------------------------------------------

    st.subheader("Most Common First Crash Types")

    if not filtered_df.empty:

        crash_types = (
            filtered_df["first_crash_type"]
            .fillna("Unknown")
            .value_counts()
            .head(10)
            .reset_index()
        )

        crash_types.columns = [
            "Crash Type",
            "Number of Crashes"
        ]

        fig_types = px.bar(
            crash_types,
            x="Number of Crashes",
            y="Crash Type",
            orientation="h",
            title="Top 10 First Crash Types"
        )

        fig_types.update_layout(
            yaxis={"categoryorder": "total ascending"}
        )

        st.plotly_chart(fig_types, width="stretch")

    else:
        st.info("No crash types to display for these filters.")


# --------------------------------------------------
# CRASH LOCATIONS
# --------------------------------------------------

elif page == "Crash Locations":

    st.title("Chicago Crash Locations")

    st.write("Explore where crashes occurred throughout Chicago.")

    map_df = df[
        (df["latitude"].notna()) &
        (df["longitude"].notna()) &
        (df["latitude"] != 0) &
        (df["longitude"] != 0)
    ]

    st.metric("Crashes with Valid Coordinates", f"{len(map_df):,}")

    st.subheader("Crash Locations Map")

    fig = px.scatter_map(
        map_df,
        lat="latitude",
        lon="longitude",
        zoom=9,
        height=600,
        map_style="open-street-map",
        title="Chicago Crash Locations",
               center={"lat": 41.8781, "lon": -87.6298},
    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("Top 10 Crash Locations")

    locations = (
        df["street_name"]
        .dropna()
        .value_counts()
        .head(10)
        .reset_index()
    )

    locations.columns = ["Street Name", "Crashes"]

    fig = px.bar(
        locations,
        x="Crashes",
        y="Street Name",
        orientation="h",
        title="Most Common Crash Locations"
    )

    st.plotly_chart(fig, width="stretch")


# --------------------------------------------------
# INJURIES & SEVERITY
# --------------------------------------------------

elif page == "Injuries & Severity":

    st.title("Injuries & Crash Severity")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Injuries",
        f"{df['injuries_total'].sum():,.0f}"
    )

    col2.metric(
        "Fatal Injuries",
        f"{df['injuries_fatal'].sum():,.0f}"
    )

    col3.metric(
        "Crashes with Fatal Injuries",
        f"{(df['injuries_fatal'].dropna() > 0).sum():,}"
    )

    st.subheader("Most Severe Injuries")

    severity = (
        df["most_severe_injury"]
        .fillna("Unknown")
        .value_counts()
        .reset_index()
    )

    severity.columns = ["Injury Type", "Crashes"]

    fig = px.bar(
        severity,
        x="Injury Type",
        y="Crashes",
        title="Crashes by Most Severe Injury"
    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("Types of Injuries")

    injury_types = df[
        [
            "injuries_fatal",
            "injuries_incapacitating",
            "injuries_non_incapacitating",
            "injuries_reported_not_evident",
            "injuries_no_indication",
            "injuries_unknown"
        ]
    ].sum().reset_index()

    injury_types.columns = ["Injury Type", "Total"]

    fig = px.bar(
        injury_types,
        x="Injury Type",
        y="Total",
        title="Reported Injury Counts"
    )

    st.plotly_chart(fig, width="stretch")


# --------------------------------------------------
# CONDITIONS & CAUSES
# --------------------------------------------------

elif page == "Conditions & Causes":

    st.title("Crash Conditions & Causes")

    st.subheader("Weather Conditions")

    weather = (
        df["weather_condition"]
        .fillna("Unknown")
        .value_counts()
        .head(10)
        .reset_index()
    )

    weather.columns = ["Weather", "Crashes"]

    fig = px.bar(
        weather,
        x="Weather",
        y="Crashes"
    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("Lighting Conditions")

    lighting = (
        df["lighting_condition"]
        .fillna("Unknown")
        .value_counts()
        .reset_index()
    )

    lighting.columns = ["Lighting", "Crashes"]

    fig = px.bar(
        lighting,
        x="Lighting",
        y="Crashes"
    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("Road Surface Conditions")

    road = (
        df["roadway_surface_cond"]
        .fillna("Unknown")
        .value_counts()
        .reset_index()
    )

    road.columns = ["Road Condition", "Crashes"]

    fig = px.bar(
        road,
        x="Road Condition",
        y="Crashes"
    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("Primary Contributing Causes")

    causes = (
        df["prim_contributory_cause"]
        .fillna("Unknown")
        .value_counts()
        .head(10)
        .reset_index()
    )

    causes.columns = ["Cause", "Crashes"]

    fig = px.bar(
        causes,
        x="Crashes",
        y="Cause",
        orientation="h"
    )

    st.plotly_chart(fig, width="stretch")


# --------------------------------------------------
# TIME ANALYSIS
# --------------------------------------------------

elif page == "Time Analysis":

    st.title("Crash Time Analysis")

    st.subheader("Crashes by Hour")

    hours = (
        df["crash_hour"]
        .value_counts()
        .sort_index()
        .reset_index()
    )

    hours.columns = ["Hour", "Crashes"]

    fig = px.bar(
        hours,
        x="Hour",
        y="Crashes",
        title="Crashes by Hour of Day"
    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("Crashes by Day of Week")

    days = (
        df["crash_day_of_week"]
        .fillna("Unknown")
        .value_counts()
        .reset_index()
    )

    days.columns = ["Day", "Crashes"]

    fig = px.bar(
        days,
        x="Day",
        y="Crashes",
        title="Crashes by Day of Week"
    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("Crashes by Month")

    months = (
        df["crash_month"]
        .value_counts()
        .sort_index()
        .reset_index()
    )

    months.columns = ["Month", "Crashes"]

    fig = px.bar(
        months,
        x="Month",
        y="Crashes",
        title="Crashes by Month of Year"
    )

    st.plotly_chart(fig, width="stretch")


# --------------------------------------------------
# ROADWAY & WORK ZONES
# --------------------------------------------------

elif page == "Roadway & Work Zones":

    st.title("Roadway & Work Zone Analysis")

    st.subheader("Trafficway Types")

    trafficways = (
        df["trafficway_type"]
        .fillna("Unknown")
        .value_counts()
        .head(10)
        .reset_index()
    )

    trafficways.columns = ["Trafficway", "Crashes"]

    fig = px.bar(
        trafficways,
        x="Crashes",
        y="Trafficway",
        orientation="h"
    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("Posted Speed Limits")

    speeds = (
        df["posted_speed_limit"]
        .value_counts()
        .sort_index()
        .reset_index()
    )

    speeds.columns = ["Speed Limit", "Crashes"]

    fig = px.bar(
        speeds,
        x="Speed Limit",
        y="Crashes"
    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("Traffic Control Devices")

    controls = (
        df["traffic_control_device"]
        .fillna("Unknown")
        .value_counts()
        .head(10)
        .reset_index()
    )

    controls.columns = ["Traffic Control", "Crashes"]

    fig = px.bar(
        controls,
        x="Crashes",
        y="Traffic Control",
        orientation="h"
    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("Work Zone Crashes")

    work_zones = (
        df["work_zone_i"]
        .fillna("Unknown")
        .value_counts()
        .reset_index()
    )

    work_zones.columns = ["Work Zone", "Crashes"]

    fig = px.bar(
        work_zones,
        x="Work Zone",
        y="Crashes"
    )

    st.plotly_chart(fig, width="stretch")
