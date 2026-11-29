# 📶 Wi-Fi Network Performance Monitor

A Python-based Wi-Fi monitoring application built with Streamlit to analyze wireless network performance, monitor connection details, and track historical network measurements.

## 🚀 Overview

The Wi-Fi Network Performance Monitor helps users evaluate their current wireless network performance through real-time measurements and an interactive dashboard.

It collects Wi-Fi connection information, measures network performance, evaluates network health, and stores test results in an SQLite database for historical analysis.

## ✨ Features

- **Wi-Fi Signal Monitoring:** Displays wireless signal strength as a percentage.
- **Latency Measurement:** Measures average network response time using ping tests.
- **Packet Loss Detection:** Calculates the percentage of lost packets.
- **Jitter Estimation:** Estimates network jitter using variations in consecutive ping response times.
- **Internet Speed Testing:** Measures download and upload speeds in Mbps.
- **Wireless Connection Details:** Displays SSID, connection state, channel, radio type, authentication, encryption cipher, and receive/transmit rates.
- **Network Health Assessment:** Evaluates network conditions using predefined performance thresholds.
- **Historical Performance Tracking:** Stores measurements in an SQLite database.
- **Data Visualization:** Displays historical performance trends through charts.
- **CSV Export:** Allows users to download recorded network performance data.

## 🛠️ Technologies Used

- Python
- Streamlit
- Pandas
- Matplotlib
- Speedtest
- SQLite
- Windows `netsh` and ping commands

## 📊 Performance Metrics

The application monitors the following parameters:

| Metric | Description |
|---|---|
| Signal Strength | Wi-Fi signal quality in percentage |
| Latency | Average network response time in milliseconds |
| Packet Loss | Percentage of unsuccessful ping packets |
| Jitter | Variation in consecutive ping response times |
| Download Speed | Internet download speed in Mbps |
| Upload Speed | Internet upload speed in Mbps |

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/wifi-network-performance-monitor.git
```

### 2. Navigate to the project directory

```bash
cd wifi-network-performance-monitor
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install streamlit pandas matplotlib speedtest-cli
```

### 6. Run the application

```bash
python -m streamlit run app.py
```

The application will open in your browser at:

```text
http://localhost:8501
```

## 🗂️ Project Structure

```text
wifi-network-performance-monitor/
│
├── app.py
├── wifi_history.db
├── README.md
└── .gitignore
```

The SQLite database is created automatically when the application runs, if it does not already exist.

## 🖥️ Platform Compatibility

- Designed primarily for Windows.
- Uses Windows networking commands to retrieve wireless connection information.
- Requires an active network connection for internet speed and latency measurements.

## 📌 Future Improvements

- Advanced network diagnostics and troubleshooting suggestions.
- Improved network health assessment using additional performance metrics.
- Monitoring and comparison of multiple Wi-Fi networks.
- More detailed performance analytics and reporting.

## 👩‍💻 Author

**Gorli Sanjana**

B.Tech – Computer Science and Engineering

---

*Developed as a practical project to monitor, analyze, and understand Wi-Fi network performance.*
