
import pandas as pd
import numpy as np
from pathlib import Path

# =====================================
# 1. PROJECT CONFIGURATION
# =====================================

np.random.seed(42)

BASE_DIR = Path(__file__).resolve().parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "output"

for folder in [RAW_DIR, PROCESSED_DIR, OUTPUT_DIR]:
    folder.mkdir(parents=True, exist_ok=True)


# =====================================
# 2. SATELLITE MASTER DATA
# =====================================

satellites = [
    {
        "satellite_id": "CH3-LM",
        "satellite_name": "Chandrayaan-3 Vikram Lander",
        "mission": "Chandrayaan-3",
        "agency": "ISRO",
        "satellite_type": "Lunar Lander"
    },
    {
        "satellite_id": "CH3-RV",
        "satellite_name": "Chandrayaan-3 Pragyan Rover",
        "mission": "Chandrayaan-3",
        "agency": "ISRO",
        "satellite_type": "Lunar Rover"
    },
    {
        "satellite_id": "ADL1",
        "satellite_name": "Aditya-L1",
        "mission": "Aditya-L1",
        "agency": "ISRO",
        "satellite_type": "Solar Observatory"
    },
    {
        "satellite_id": "ASTROSAT",
        "satellite_name": "AstroSat",
        "mission": "AstroSat",
        "agency": "ISRO",
        "satellite_type": "Space Observatory"
    }
]

satellite_df = pd.DataFrame(satellites)

satellite_df.to_csv(
    RAW_DIR / "satellites.csv",
    index=False
)


# =====================================
# 3. PAYLOAD MASTER DATA
# =====================================

payloads = [
    {
        "payload_id": "CH3-P01",
        "satellite_id": "CH3-LM",
        "payload_name": "ChaSTE",
        "payload_type": "Thermal Probe",
        "application": "Lunar Surface Temperature"
    },
    {
        "payload_id": "CH3-P02",
        "satellite_id": "CH3-LM",
        "payload_name": "ILSA",
        "payload_type": "Seismometer",
        "application": "Lunar Seismic Activity"
    },
    {
        "payload_id": "CH3-P03",
        "satellite_id": "CH3-LM",
        "payload_name": "RAMBHA-LP",
        "payload_type": "Langmuir Probe",
        "application": "Lunar Plasma Environment"
    },
    {
        "payload_id": "CH3-P04",
        "satellite_id": "CH3-RV",
        "payload_name": "APXS",
        "payload_type": "X-ray Spectrometer",
        "application": "Elemental Composition"
    },
    {
        "payload_id": "CH3-P05",
        "satellite_id": "CH3-RV",
        "payload_name": "LIBS",
        "payload_type": "Spectrometer",
        "application": "Elemental Composition"
    },
    {
        "payload_id": "ADL1-P01",
        "satellite_id": "ADL1",
        "payload_name": "VELC",
        "payload_type": "Coronagraph",
        "application": "Solar Corona Observation"
    },
    {
        "payload_id": "ADL1-P02",
        "satellite_id": "ADL1",
        "payload_name": "SUIT",
        "payload_type": "Solar Imager",
        "application": "Solar Ultraviolet Imaging"
    },
    {
        "payload_id": "ADL1-P03",
        "satellite_id": "ADL1",
        "payload_name": "SoLEXS",
        "payload_type": "X-ray Spectrometer",
        "application": "Solar X-ray Observation"
    },
    {
        "payload_id": "ADL1-P04",
        "satellite_id": "ADL1",
        "payload_name": "ASPEX",
        "payload_type": "Particle Analyzer",
        "application": "Solar Wind Analysis"
    },
    {
        "payload_id": "ASTRO-P01",
        "satellite_id": "ASTROSAT",
        "payload_name": "UVIT",
        "payload_type": "Ultraviolet Telescope",
        "application": "Ultraviolet Astronomy"
    }
]

payload_df = pd.DataFrame(payloads)

payload_df.to_csv(
    RAW_DIR / "payloads.csv",
    index=False
)


# =====================================
# 4. TELEMETRY PARAMETERS
# =====================================

parameters = {
    "Power": {
        "battery_voltage": {
            "unit": "V",
            "minimum": 24,
            "maximum": 30,
            "warning_min": 25,
            "warning_max": 29
        },
        "battery_current": {
            "unit": "A",
            "minimum": 1,
            "maximum": 5,
            "warning_min": 1.5,
            "warning_max": 4.5
        }
    },

    "Thermal": {
        "temperature": {
            "unit": "C",
            "minimum": -10,
            "maximum": 60,
            "warning_min": 0,
            "warning_max": 45
        }
    },

    "Communication": {
        "signal_strength": {
            "unit": "dBm",
            "minimum": -110,
            "maximum": -50,
            "warning_min": -100,
            "warning_max": -60
        }
    },

    "Attitude": {
        "roll": {
            "unit": "degree",
            "minimum": -10,
            "maximum": 10,
            "warning_min": -5,
            "warning_max": 5
        },
        "pitch": {
            "unit": "degree",
            "minimum": -10,
            "maximum": 10,
            "warning_min": -5,
            "warning_max": 5
        },
        "yaw": {
            "unit": "degree",
            "minimum": -10,
            "maximum": 10,
            "warning_min": -5,
            "warning_max": 5
        }
    },

    "Computer": {
        "cpu_usage": {
            "unit": "%",
            "minimum": 0,
            "maximum": 100,
            "warning_min": 0,
            "warning_max": 80
        },
        "memory_usage": {
            "unit": "%",
            "minimum": 0,
            "maximum": 100,
            "warning_min": 0,
            "warning_max": 85
        }
    },

    "Payload": {
        "payload_temperature": {
            "unit": "C",
            "minimum": -20,
            "maximum": 70,
            "warning_min": -10,
            "warning_max": 55
        }
    }
}


# =====================================
# 5. GENERATE SIMULATED TELEMETRY
# =====================================

records = []

timestamps = pd.date_range(
    start="2026-11-26 00:00:00",
    periods=288,
    freq="5min",
    tz="UTC"
)

for satellite in satellites:

    satellite_id = satellite["satellite_id"]

    for timestamp in timestamps:

        for subsystem, parameter_list in parameters.items():

            for parameter, config in parameter_list.items():

                minimum = config["minimum"]
                maximum = config["maximum"]

                value = np.random.uniform(
                    minimum,
                    maximum
                )

                # Inject occasional abnormal readings
                if np.random.random() < 0.02:

                    if parameter in [
                        "temperature",
                        "payload_temperature"
                    ]:
                        value = maximum + np.random.uniform(1, 10)

                    elif parameter == "battery_voltage":
                        value = minimum - np.random.uniform(1, 4)

                    elif parameter == "signal_strength":
                        value = minimum - np.random.uniform(1, 10)

                    else:
                        value = maximum + np.random.uniform(1, 10)

                # Determine status
                if value < minimum or value > maximum:

                    status = "CRITICAL"

                elif (
                    value < config["warning_min"]
                    or value > config["warning_max"]
                ):

                    status = "WARNING"

                else:

                    status = "NORMAL"

                records.append({
                    "timestamp_utc": timestamp,
                    "satellite_id": satellite_id,
                    "subsystem": subsystem,
                    "parameter": parameter,
                    "value": round(float(value), 2),
                    "unit": config["unit"],
                    "data_source": "SIMULATED",
                    "status": status
                })


telemetry_df = pd.DataFrame(records)

telemetry_df.to_csv(
    RAW_DIR / "telemetry.csv",
    index=False
)


# =====================================
# 6. CREATE REAL DATA IMPORT TEMPLATE
# =====================================

real_template = pd.DataFrame(columns=[
    "timestamp_utc",
    "satellite_id",
    "subsystem",
    "parameter",
    "value",
    "unit",
    "data_source",
    "status"
])

real_template.to_csv(
    RAW_DIR / "real_telemetry_template.csv",
    index=False
)


# =====================================
# 7. DATASET SUMMARY
# =====================================

summary = {
    "total_satellites": len(satellite_df),
    "total_payloads": len(payload_df),
    "total_telemetry_records": len(telemetry_df),
    "normal_records": len(
        telemetry_df[telemetry_df["status"] == "NORMAL"]
    ),
    "warning_records": len(
        telemetry_df[telemetry_df["status"] == "WARNING"]
    ),
    "critical_records": len(
        telemetry_df[telemetry_df["status"] == "CRITICAL"]
    )
}

summary_df = pd.DataFrame(
    list(summary.items()),
    columns=["Metric", "Value"]
)

summary_df.to_csv(
    PROCESSED_DIR / "dataset_summary.csv",
    index=False
)


# =====================================
# 8. DISPLAY RESULTS
# =====================================

print("\nSATELLITE TELEMETRY DATASET CREATED")

print("\nSatellite Information:")
print(satellite_df)

print("\nPayload Information:")
print(payload_df)

print("\nTelemetry Sample:")
print(telemetry_df.head(10))

print("\nDataset Summary:")
print(summary_df)

print("\nTelemetry Shape:", telemetry_df.shape)

print("\nDataset generation completed successfully!")
