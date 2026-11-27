
import pandas as pd


# =====================================
# 1. ALERT CONFIGURATION
# =====================================

ALERT_RULES = {

    "battery_voltage": {
        "warning_min": 25,
        "warning_max": 29,
        "critical_min": 24,
        "critical_max": 30,
        "unit": "V"
    },

    "battery_current": {
        "warning_min": 1.5,
        "warning_max": 4.5,
        "critical_min": 1,
        "critical_max": 5,
        "unit": "A"
    },

    "temperature": {
        "warning_min": 0,
        "warning_max": 45,
        "critical_min": -10,
        "critical_max": 60,
        "unit": "°C"
    },

    "payload_temperature": {
        "warning_min": -10,
        "warning_max": 55,
        "critical_min": -20,
        "critical_max": 70,
        "unit": "°C"
    },

    "signal_strength": {
        "warning_min": -100,
        "warning_max": -60,
        "critical_min": -110,
        "critical_max": -50,
        "unit": "dBm"
    },

    "roll": {
        "warning_min": -5,
        "warning_max": 5,
        "critical_min": -10,
        "critical_max": 10,
        "unit": "degree"
    },

    "pitch": {
        "warning_min": -5,
        "warning_max": 5,
        "critical_min": -10,
        "critical_max": 10,
        "unit": "degree"
    },

    "yaw": {
        "warning_min": -5,
        "warning_max": 5,
        "critical_min": -10,
        "critical_max": 10,
        "unit": "degree"
    },

    "cpu_usage": {
        "warning_min": 0,
        "warning_max": 80,
        "critical_min": 0,
        "critical_max": 100,
        "unit": "%"
    },

    "memory_usage": {
        "warning_min": 0,
        "warning_max": 85,
        "critical_min": 0,
        "critical_max": 100,
        "unit": "%"
    }
}


# =====================================
# 2. DETECT ALERT STATUS
# =====================================

def detect_status(parameter, value):

    if parameter not in ALERT_RULES:
        return "UNKNOWN"

    rule = ALERT_RULES[parameter]

    if (
        value < rule["critical_min"]
        or value > rule["critical_max"]
    ):
        return "CRITICAL"

    if (
        value < rule["warning_min"]
        or value > rule["warning_max"]
    ):
        return "WARNING"

    return "NORMAL"


# =====================================
# 3. GENERATE ALERT MESSAGE
# =====================================

def generate_message(parameter, value, status):

    if status == "CRITICAL":
        return f"Critical {parameter} reading detected: {value}"

    if status == "WARNING":
        return f"Warning: {parameter} reading requires attention: {value}"

    return "Parameter operating within configured limits"


# =====================================
# 4. PROCESS TELEMETRY
# =====================================

def process_alerts(telemetry_df):

    df = telemetry_df.copy()

    df["alert_status"] = df.apply(
        lambda row: detect_status(
            row["parameter"],
            row["value"]
        ),
        axis=1
    )

    df["alert_message"] = df.apply(
        lambda row: generate_message(
            row["parameter"],
            row["value"],
            row["alert_status"]
        ),
        axis=1
    )

    return df


# =====================================
# 5. FILTER ABNORMAL ALERTS
# =====================================

def get_abnormal_alerts(telemetry_df):

    df = process_alerts(telemetry_df)

    alerts = df[
        df["alert_status"].isin([
            "WARNING",
            "CRITICAL"
        ])
    ].copy()

    return alerts.sort_values(
        "timestamp_utc",
        ascending=False
    )


# =====================================
# 6. ALERT SUMMARY
# =====================================

def get_alert_summary(telemetry_df):

    df = process_alerts(telemetry_df)

    summary = (
        df.groupby(
            ["satellite_id", "alert_status"]
        )
        .size()
        .unstack(fill_value=0)
        .reset_index()
    )

    for status in ["NORMAL", "WARNING", "CRITICAL"]:
        if status not in summary.columns:
            summary[status] = 0

    return summary


# =====================================
# 7. TEST
# =====================================

if __name__ == "__main__":

    df = pd.read_csv(
        "data/raw/telemetry.csv"
    )

    result = process_alerts(df)

    alerts = get_abnormal_alerts(df)

    print("\nALERT SUMMARY")

    print(get_alert_summary(df))

    print("\nABNORMAL ALERTS")

    print(alerts.head(10))

    alerts.to_csv(
        "output/telemetry_alerts.csv",
        index=False
    )

    print("\nAlert processing completed!")
