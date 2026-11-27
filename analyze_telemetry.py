
import pandas as pd
import numpy as np
from pathlib import Path

# ==================================
# 1. PROJECT PATHS
# ==================================

BASE_DIR = Path(__file__).resolve().parent

RAW_DIR = BASE_DIR / "data" / "raw"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ==================================
# 2. LOAD DATA
# ==================================

telemetry = pd.read_csv(
    RAW_DIR / "telemetry.csv"
)

satellites = pd.read_csv(
    RAW_DIR / "satellites.csv"
)

# Convert timestamp
telemetry["timestamp_utc"] = pd.to_datetime(
    telemetry["timestamp_utc"],
    utc=True
)

print("\nDATASET INFORMATION")
print(telemetry.info())

print("\nFIRST 5 RECORDS")
print(telemetry.head())

# ==================================
# 3. DATA CLEANING
# ==================================

print("\nMISSING VALUES")
print(telemetry.isnull().sum())

print("\nDUPLICATE RECORDS")
print(telemetry.duplicated().sum())

telemetry = telemetry.drop_duplicates()

telemetry = telemetry.dropna(
    subset=[
        "timestamp_utc",
        "satellite_id",
        "parameter",
        "value"
    ]
)

telemetry["value"] = pd.to_numeric(
    telemetry["value"],
    errors="coerce"
)

telemetry = telemetry.dropna(
    subset=["value"]
)

# ==================================
# 4. TOTAL RECORDS PER SATELLITE
# ==================================

satellite_records = (
    telemetry.groupby("satellite_id")
    .size()
    .reset_index(name="total_records")
)

print("\nRECORDS PER SATELLITE")
print(satellite_records)

satellite_records.to_csv(
    OUTPUT_DIR / "satellite_records.csv",
    index=False
)

# ==================================
# 5. BATTERY VOLTAGE ANALYSIS
# ==================================

battery = telemetry[
    telemetry["parameter"] == "battery_voltage"
]

battery_analysis = (
    battery.groupby("satellite_id")["value"]
    .agg(["mean", "min", "max"])
    .reset_index()
)

battery_analysis.columns = [
    "satellite_id",
    "average_voltage",
    "minimum_voltage",
    "maximum_voltage"
]

print("\nBATTERY VOLTAGE ANALYSIS")
print(battery_analysis)

battery_analysis.to_csv(
    OUTPUT_DIR / "battery_analysis.csv",
    index=False
)

# ==================================
# 6. TEMPERATURE ANALYSIS
# ==================================

temperature = telemetry[
    telemetry["parameter"] == "temperature"
]

temperature_analysis = (
    temperature.groupby("satellite_id")["value"]
    .agg(["mean", "min", "max"])
    .reset_index()
)

temperature_analysis.columns = [
    "satellite_id",
    "average_temperature",
    "minimum_temperature",
    "maximum_temperature"
]

print("\nTEMPERATURE ANALYSIS")
print(temperature_analysis)

temperature_analysis.to_csv(
    OUTPUT_DIR / "temperature_analysis.csv",
    index=False
)

# ==================================
# 7. CPU AND MEMORY ANALYSIS
# ==================================

computer_data = telemetry[
    telemetry["parameter"].isin([
        "cpu_usage",
        "memory_usage"
    ])
]

computer_analysis = (
    computer_data.groupby(
        ["satellite_id", "parameter"]
    )["value"]
    .mean()
    .reset_index(name="average_usage")
)

print("\nCOMPUTER ANALYSIS")
print(computer_analysis)

computer_analysis.to_csv(
    OUTPUT_DIR / "computer_analysis.csv",
    index=False
)

# ==================================
# 8. STATUS ANALYSIS
# ==================================

status_analysis = (
    telemetry.groupby(
        ["satellite_id", "status"]
    )
    .size()
    .reset_index(name="total")
)

print("\nSATELLITE STATUS ANALYSIS")
print(status_analysis)

status_analysis.to_csv(
    OUTPUT_DIR / "status_analysis.csv",
    index=False
)

# ==================================
# 9. SUBSYSTEM ANALYSIS
# ==================================

subsystem_analysis = (
    telemetry.groupby(
        ["satellite_id", "subsystem"]
    )
    .agg(
        average_value=("value", "mean"),
        total_records=("value", "count"),
        critical_records=(
            "status",
            lambda x: (x == "CRITICAL").sum()
        ),
        warning_records=(
            "status",
            lambda x: (x == "WARNING").sum()
        )
    )
    .reset_index()
)

print("\nSUBSYSTEM ANALYSIS")
print(subsystem_analysis)

subsystem_analysis.to_csv(
    OUTPUT_DIR / "subsystem_analysis.csv",
    index=False
)

# ==================================
# 10. ABNORMAL TELEMETRY DETECTION
# ==================================

abnormal_data = telemetry[
    telemetry["status"].isin([
        "WARNING",
        "CRITICAL"
    ])
].copy()

print("\nABNORMAL TELEMETRY RECORDS")
print(abnormal_data.head(20))

abnormal_data.to_csv(
    OUTPUT_DIR / "abnormal_telemetry.csv",
    index=False
)

# ==================================
# 11. PARAMETER STATISTICS
# ==================================

parameter_statistics = (
    telemetry.groupby(
        ["subsystem", "parameter", "unit"]
    )["value"]
    .agg(
        average="mean",
        minimum="min",
        maximum="max",
        standard_deviation="std"
    )
    .reset_index()
)

print("\nPARAMETER STATISTICS")
print(parameter_statistics)

parameter_statistics.to_csv(
    OUTPUT_DIR / "parameter_statistics.csv",
    index=False
)

# ==================================
# 12. FINAL SUMMARY
# ==================================

print("\n========== FINAL SUMMARY ==========")

print("Total Satellites:", satellites.shape[0])

print("Total Telemetry Records:", len(telemetry))

print(
    "Normal Records:",
    (telemetry["status"] == "NORMAL").sum()
)

print(
    "Warning Records:",
    (telemetry["status"] == "WARNING").sum()
)

print(
    "Critical Records:",
    (telemetry["status"] == "CRITICAL").sum()
)

print("\nAnalysis Completed Successfully!")

print("Reports saved inside output folder.")
