
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
import streamlit as st
import pandas as pd
import time

from live_telemetry import generate_live_telemetry
from alert_engine import process_alerts

from alert_engine import (
    process_alerts,
    get_abnormal_alerts,
    get_alert_summary
)
from alert_engine import detect_status

print(detect_status("battery_voltage", 23.5))
print(detect_status("temperature", 50))
print(detect_status("cpu_usage", 95))
print(detect_status("signal_strength", -115))
# =========================================
# 1. PAGE CONFIGURATION
# =========================================

st.set_page_config(
    page_title="ISRO Satellite Telemetry",
    page_icon="🛰️",
    layout="wide"
)

st.title("🛰️ ISRO Satellite Telemetry Dashboard")

st.caption(
    "Satellite Health | Engineering Telemetry | Payload Monitoring"
)

# =========================================
# 2. LOAD DATA
# =========================================

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"

@st.cache_data
def load_data():

    telemetry = pd.read_csv(
        RAW_DIR / "telemetry.csv"
    )

    satellites = pd.read_csv(
        RAW_DIR / "satellites.csv"
    )

    payloads = pd.read_csv(
        RAW_DIR / "payloads.csv"
    )

    telemetry["timestamp_utc"] = pd.to_datetime(
        telemetry["timestamp_utc"],
        utc=True
    )

    telemetry["value"] = pd.to_numeric(
        telemetry["value"],
        errors="coerce"
    )

    return telemetry, satellites, payloads


try:
    telemetry, satellites, payloads = load_data()
    telemetry = process_alerts(telemetry)

except FileNotFoundError:
    st.error(
        "Dataset not found. Run generate_dataset.py first."
    )
    st.stop()


# =========================================
# 3. SIDEBAR FILTERS
# =========================================

st.sidebar.title("Dashboard Filters")

satellite_options = satellites["satellite_name"].tolist()

selected_satellite = st.sidebar.selectbox(
    "Select Satellite",
    satellite_options
)

selected_id = satellites.loc[
    satellites["satellite_name"] == selected_satellite,
    "satellite_id"
].iloc[0]

selected_parameter = st.sidebar.selectbox(
    "Select Parameter",
    sorted(telemetry["parameter"].unique())
)

selected_subsystem = st.sidebar.selectbox(
    "Select Subsystem",
    ["All"] + sorted(telemetry["subsystem"].unique())
)

# =========================================
# 4. FILTER DATA
# =========================================

filtered_data = telemetry[
    telemetry["satellite_id"] == selected_id
].copy()

if filtered_data.empty:
    st.warning("No telemetry available.")
    st.stop()

min_date = filtered_data["timestamp_utc"].min().date()
max_date = filtered_data["timestamp_utc"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:

    start_date, end_date = date_range

    filtered_data = filtered_data[
        (filtered_data["timestamp_utc"].dt.date >= start_date)
        &
        (filtered_data["timestamp_utc"].dt.date <= end_date)
    ]

if selected_subsystem != "All":

    filtered_data = filtered_data[
        filtered_data["subsystem"] == selected_subsystem
    ]

if filtered_data.empty:
    st.warning("No records available for the selected filters.")
    st.stop()


# =========================================
# 5. SATELLITE INFORMATION
# =========================================

satellite_info = satellites[
    satellites["satellite_id"] == selected_id
].iloc[0]

st.subheader(selected_satellite)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Mission",
    satellite_info["mission"]
)

col2.metric(
    "Satellite Type",
    satellite_info["satellite_type"]
)

col3.metric(
    "Telemetry Records",
    f"{len(filtered_data):,}"
)

st.caption(
    "Data source: Simulated engineering telemetry"
)


# =========================================
# 6. HEALTH STATUS
# =========================================

st.divider()

st.subheader("Satellite Health Overview")

normal_count = (
    filtered_data["status"] == "NORMAL"
).sum()

warning_count = (
    filtered_data["status"] == "WARNING"
).sum()

critical_count = (
    filtered_data["status"] == "CRITICAL"
).sum()

total_count = len(filtered_data)

health1, health2, health3, health4 = st.columns(4)

health1.metric("Total Records", total_count)

health2.metric("Normal", normal_count)

health3.metric("Warning", warning_count)

health4.metric("Critical", critical_count)

# =========================================
# 7. BATTERY MONITORING
# =========================================

st.divider()

st.subheader("⚡ Power System Monitoring")

battery_data = filtered_data[
    filtered_data["parameter"] == "battery_voltage"
]

current_data = filtered_data[
    filtered_data["parameter"] == "battery_current"
]

power1, power2 = st.columns(2)

if not battery_data.empty:

    avg_voltage = battery_data["value"].mean()

    power1.metric(
        "Average Battery Voltage",
        f"{avg_voltage:.2f} V"
    )

    fig_voltage = px.line(
        battery_data,
        x="timestamp_utc",
        y="value",
        title="Battery Voltage Trend",
        labels={
            "timestamp_utc": "Time (UTC)",
            "value": "Voltage (V)"
        }
    )

    power1.plotly_chart(
        fig_voltage,
        use_container_width=True
    )

if not current_data.empty:

    avg_current = current_data["value"].mean()

    power2.metric(
        "Average Battery Current",
        f"{avg_current:.2f} A"
    )

    fig_current = px.line(
        current_data,
        x="timestamp_utc",
        y="value",
        title="Battery Current Trend",
        labels={
            "timestamp_utc": "Time (UTC)",
            "value": "Current (A)"
        }
    )

    power2.plotly_chart(
        fig_current,
        use_container_width=True
    )


# =========================================
# 8. THERMAL MONITORING
# =========================================

st.divider()

st.subheader("🌡️ Thermal Monitoring")

thermal_data = filtered_data[
    filtered_data["parameter"] == "temperature"
]

payload_temperature = filtered_data[
    filtered_data["parameter"] == "payload_temperature"
]

thermal1, thermal2 = st.columns(2)

if not thermal_data.empty:

    thermal1.metric(
        "Average Satellite Temperature",
        f"{thermal_data['value'].mean():.2f} °C"
    )

    fig_temp = px.line(
        thermal_data,
        x="timestamp_utc",
        y="value",
        title="Satellite Temperature Trend"
    )

    thermal1.plotly_chart(
        fig_temp,
        use_container_width=True
    )

if not payload_temperature.empty:

    thermal2.metric(
        "Average Payload Temperature",
        f"{payload_temperature['value'].mean():.2f} °C"
    )

    fig_payload_temp = px.line(
        payload_temperature,
        x="timestamp_utc",
        y="value",
        title="Payload Temperature Trend"
    )

    thermal2.plotly_chart(
        fig_payload_temp,
        use_container_width=True
    )


# =========================================
# 9. COMMUNICATION MONITORING
# =========================================

st.divider()

st.subheader("📡 Communication Monitoring")

communication_data = filtered_data[
    filtered_data["parameter"] == "signal_strength"
]

if not communication_data.empty:

    st.metric(
        "Average Signal Strength",
        f"{communication_data['value'].mean():.2f} dBm"
    )

    fig_signal = px.line(
        communication_data,
        x="timestamp_utc",
        y="value",
        title="Communication Signal Strength"
    )

    st.plotly_chart(
        fig_signal,
        use_container_width=True
    )


# =========================================
# 10. ATTITUDE MONITORING
# =========================================

st.divider()

st.subheader("🧭 Attitude Monitoring")

attitude_data = filtered_data[
    filtered_data["parameter"].isin([
        "roll",
        "pitch",
        "yaw"
    ])
]

if not attitude_data.empty:

    fig_attitude = px.line(
        attitude_data,
        x="timestamp_utc",
        y="value",
        color="parameter",
        title="Roll, Pitch and Yaw"
    )

    st.plotly_chart(
        fig_attitude,
        use_container_width=True
    )


# =========================================
# 11. CPU AND MEMORY MONITORING
# =========================================

st.divider()

st.subheader("💻 Onboard Computer Monitoring")

computer_data = filtered_data[
    filtered_data["parameter"].isin([
        "cpu_usage",
        "memory_usage"
    ])
]

if not computer_data.empty:

    fig_computer = px.line(
        computer_data,
        x="timestamp_utc",
        y="value",
        color="parameter",
        title="CPU and Memory Usage",
        labels={
            "value": "Usage (%)",
            "timestamp_utc": "Time (UTC)"
        }
    )

    st.plotly_chart(
        fig_computer,
        use_container_width=True
    )


# =========================================
# 12. PAYLOAD INFORMATION
# =========================================

st.divider()

st.subheader("🔬 Payload Information")

satellite_payloads = payloads[
    payloads["satellite_id"] == selected_id
]

if not satellite_payloads.empty:

    st.dataframe(
        satellite_payloads,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No payload master records available.")


# =========================================
# 13. ABNORMAL TELEMETRY
# =========================================

st.divider()

st.subheader("🚨 Abnormal Telemetry Records")

abnormal_data = filtered_data[
    filtered_data["status"].isin([
        "WARNING",
        "CRITICAL"
    ])
]

if not abnormal_data.empty:

    st.dataframe(
        abnormal_data.sort_values(
            "timestamp_utc",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

else:

    st.success("No abnormal records found.")


# =========================================
# 14. PARAMETER FILTER
# =========================================

st.divider()

st.subheader("📊 Parameter Analysis")

parameter_data = filtered_data[
    filtered_data["parameter"] == selected_parameter
]

if not parameter_data.empty:

    st.dataframe(
        parameter_data,
        use_container_width=True,
        hide_index=True
    )


# =========================================
# 15. DOWNLOAD CSV
# =========================================

st.divider()

st.subheader("⬇️ Download Telemetry Data")

csv_data = filtered_data.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="Download Filtered Telemetry CSV",
    data=csv_data,
    file_name="isro_telemetry.csv",
    mime="text/csv"
)

st.success("Satellite telemetry dashboard loaded successfully.")

st.caption(
    "Educational demonstration using synthetic telemetry. "
    "Values and health thresholds are not actual ISRO flight data."
)
