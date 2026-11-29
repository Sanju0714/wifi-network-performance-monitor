
import streamlit as st
import subprocess
import re
import statistics
import pandas as pd
import speedtest
import sqlite3
from datetime import datetime

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Wi-Fi Network Performance Monitor",
    page_icon="📶",
    layout="wide"
)

st.title("📶 Wi-Fi Network Performance Monitor")

st.write(
    "Monitor Wi-Fi signal strength, network performance, "
    "wireless connection details, security and historical measurements."
)

DB_NAME = "wifi_history.db"


# ==========================================
# 1. SQLITE DATABASE
# ==========================================

def create_database():

    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS network_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            test_time TEXT,
            signal_strength REAL,
            latency REAL,
            packet_loss REAL,
            jitter REAL,
            download_speed REAL,
            upload_speed REAL
        )
    """)

    conn.commit()
    conn.close()


def save_test(
    signal, latency, packet_loss,
    jitter, download, upload
):

    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        INSERT INTO network_history (
            test_time,
            signal_strength,
            latency,
            packet_loss,
            jitter,
            download_speed,
            upload_speed
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        signal,
        latency,
        packet_loss,
        jitter,
        download,
        upload
    ))

    conn.commit()
    conn.close()


def load_history():

    conn = sqlite3.connect(DB_NAME)

    df = pd.read_sql_query("""
        SELECT
            test_time AS Test,
            signal_strength AS 'Signal Strength',
            latency AS Latency,
            packet_loss AS 'Packet Loss',
            jitter AS Jitter,
            download_speed AS 'Download Speed',
            upload_speed AS 'Upload Speed'
        FROM network_history
        ORDER BY id ASC
    """, conn)

    conn.close()

    return df


def clear_history():

    conn = sqlite3.connect(DB_NAME)

    conn.execute("DELETE FROM network_history")

    conn.commit()
    conn.close()


create_database()


# ==========================================
# 2. GET WI-FI CONNECTION DETAILS
# ==========================================

def get_wifi_details():

    try:

        result = subprocess.run(
            ["netsh", "wlan", "show", "interfaces"],
            capture_output=True,
            text=True,
            timeout=10
        )

        details = {}

        fields = {
            "State": "Connection State",
            "SSID": "Wi-Fi Network",
            "BSSID": "Access Point BSSID",
            "Radio type": "Radio Type",
            "Channel": "Channel",
            "Receive rate (Mbps)": "Receive Rate (Mbps)",
            "Transmit rate (Mbps)": "Transmit Rate (Mbps)",
            "Authentication": "Authentication",
            "Cipher": "Encryption Cipher"
        }

        for line in result.stdout.splitlines():

            if ":" in line:

                key, value = line.split(":", 1)

                key = key.strip()
                value = value.strip()

                if key in fields and value:

                    details[fields[key]] = value

        # Extract signal strength separately
        signal_match = re.search(
            r"Signal\s*:\s*(\d+)%",
            result.stdout,
            re.IGNORECASE
        )

        if signal_match:
            details["Signal Strength"] = signal_match.group(1) + "%"

        return details

    except Exception:

        return {}


# ==========================================
# 3. GET WI-FI SIGNAL STRENGTH
# ==========================================

def get_wifi_signal():

    details = get_wifi_details()

    signal = details.get("Signal Strength")

    if signal:

        match = re.search(r"(\d+)", signal)

        if match:
            return int(match.group(1))

    return None


# ==========================================
# 4. LATENCY, PACKET LOSS AND JITTER
# ==========================================

def test_network():

    try:

        result = subprocess.run(
            ["ping", "-n", "10", "8.8.8.8"],
            capture_output=True,
            text=True,
            timeout=25
        )

        output = result.stdout

        times = re.findall(
            r"time[=<](\d+)ms",
            output,
            re.IGNORECASE
        )

        lost = re.search(
            r"\((\d+)%\s*loss\)",
            output,
            re.IGNORECASE
        )

        latency_values = [
            int(value) for value in times
        ]

        packet_loss = (
            int(lost.group(1))
            if lost else None
        )

        if latency_values:

            avg_latency = round(
                statistics.mean(latency_values), 2
            )

            # Average absolute difference between
            # consecutive successful ping responses

            differences = [
                abs(
                    latency_values[i] -
                    latency_values[i - 1]
                )
                for i in range(1, len(latency_values))
            ]

            jitter = (
                round(statistics.mean(differences), 2)
                if differences else 0
            )

        else:

            avg_latency = None
            jitter = None

        return avg_latency, packet_loss, jitter

    except Exception:

        return None, None, None


# ==========================================
# 5. DOWNLOAD AND UPLOAD SPEED
# ==========================================

def test_speed():

    try:

        speed_test = speedtest.Speedtest()

        speed_test.get_best_server()

        download = round(
            speed_test.download() / 1_000_000, 2
        )

        upload = round(
            speed_test.upload() / 1_000_000, 2
        )

        return download, upload

    except Exception:

        return None, None


# ==========================================
# 6. RUN NETWORK PERFORMANCE TEST
# ==========================================

if st.button("Run Network Performance Test"):

    with st.spinner(
        "Testing your Wi-Fi network. Please wait..."
    ):

        wifi_details = get_wifi_details()

        signal = get_wifi_signal()

        latency, packet_loss, jitter = test_network()

        download, upload = test_speed()

    # --------------------------------------
    # NETWORK PERFORMANCE RESULTS
    # --------------------------------------

    st.subheader("Network Performance Results")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Wi-Fi Signal Strength",
        f"{signal}%" if signal is not None else "Unavailable"
    )

    col2.metric(
        "Average Latency",
        f"{latency} ms" if latency is not None else "Unavailable"
    )

    col3.metric(
        "Packet Loss",
        f"{packet_loss}%" if packet_loss is not None else "Unavailable"
    )

    col4, col5, col6 = st.columns(3)

    col4.metric(
        "Jitter",
        f"{jitter} ms" if jitter is not None else "Unavailable"
    )

    col5.metric(
        "Download Speed",
        f"{download} Mbps" if download is not None else "Unavailable"
    )

    col6.metric(
        "Upload Speed",
        f"{upload} Mbps" if upload is not None else "Unavailable"
    )

    # --------------------------------------
    # WI-FI CONNECTION DETAILS
    # --------------------------------------

    st.subheader("Wi-Fi Connection Details")

    if wifi_details:

        wifi_df = pd.DataFrame(
            list(wifi_details.items()),
            columns=["Property", "Value"]
        )

        # Use regular table instead of dataframe
        st.table(wifi_df)

    else:

        st.info(
            "Wi-Fi connection details unavailable."
        )

    # --------------------------------------
    # NETWORK HEALTH ASSESSMENT
    # --------------------------------------

    st.subheader("Network Health Assessment")

    if (
        signal is not None
        and latency is not None
        and packet_loss is not None
        and jitter is not None
    ):

        if (
            signal >= 70
            and latency <= 50
            and packet_loss <= 1
            and jitter <= 10
        ):

            st.success("Network Status: Good")

        else:

            st.warning("Network Status: Needs Attention")

    else:

        st.info(
            "Insufficient data to assess network health."
        )

    # --------------------------------------
    # PERFORMANCE SUMMARY
    # --------------------------------------

    results = {
        "Metric": [
            "Signal Strength",
            "Latency",
            "Packet Loss",
            "Jitter",
            "Download Speed",
            "Upload Speed"
        ],

        "Value": [
            signal,
            latency,
            packet_loss,
            jitter,
            download,
            upload
        ]
    }

    st.subheader("Performance Summary")

    performance_df = pd.DataFrame(results)

    # Use regular table instead of dataframe
    st.table(performance_df)

    # --------------------------------------
    # SAVE RESULTS TO SQLITE
    # --------------------------------------

    save_test(
        signal,
        latency,
        packet_loss,
        jitter,
        download,
        upload
    )

    st.success(
        "Network test completed and saved to database!"
    )


# ==========================================
# 7. HISTORICAL NETWORK PERFORMANCE
# ==========================================

st.divider()

st.subheader("📊 Historical Network Performance")

history_df = load_history()

if not history_df.empty:

    history_chart = history_df.set_index("Test")

    # Latency Trend

    st.write("Latency Trend")

    if history_df["Latency"].notna().any():

        st.line_chart(
            history_chart[["Latency"]]
        )

    # Download and Upload Speed

    st.write("Download and Upload Speed Trend")

    speed_columns = [
        "Download Speed",
        "Upload Speed"
    ]

    if history_df[speed_columns].notna().any().any():

        st.line_chart(
            history_chart[speed_columns]
        )

    # Signal Strength

    st.write("Wi-Fi Signal Strength Trend")

    if history_df["Signal Strength"].notna().any():

        st.line_chart(
            history_chart[["Signal Strength"]]
        )

    # Packet Loss

    st.write("Packet Loss Trend")

    if history_df["Packet Loss"].notna().any():

        st.line_chart(
            history_chart[["Packet Loss"]]
        )

    # Jitter

    st.write("Jitter Trend")

    if history_df["Jitter"].notna().any():

        st.line_chart(
            history_chart[["Jitter"]]
        )

    # --------------------------------------
    # HISTORICAL TEST RECORDS
    # --------------------------------------

    st.subheader("Historical Test Records")

    st.dataframe(
        history_df,
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------
    # DOWNLOAD CSV REPORT
    # --------------------------------------

    csv_data = history_df.to_csv(index=False)

    st.download_button(
        label="Download Performance History (CSV)",
        data=csv_data,
        file_name="wifi_performance_history.csv",
        mime="text/csv"
    )

    # --------------------------------------
    # CLEAR HISTORY
    # --------------------------------------

    if st.button("Clear Performance History"):

        clear_history()

        st.success(
            "All historical records cleared."
        )

        st.rerun()

else:

    st.info(
        "No historical records available. "
        "Run a network performance test to begin."
    )
