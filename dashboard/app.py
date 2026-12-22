
import streamlit as st
import pandas as pd
import plotly.express as px
import requests

from datetime import datetime

# ==========================================
# KONFIGURASI SISTEM
# ==========================================

API_URL = "http://127.0.0.1:8000"


OFFLINE_TIMEOUT = 15
REFRESH_INTERVAL = 5

st.set_page_config(
    page_title="PLTS Monitoring System",
    page_icon="⚡",
    layout="wide"
)

# ==========================================
# HEADER
# ==========================================

st.title("⚡ PLTS Monitoring System")
st.subheader("PLTS Simulation")

st.caption(
    "Monitoring Baterai dan PLTS pada 3 Tower "
    "Berbasis Jaringan Lokal"
)

st.info(
    "MODE SIMULASI — Seluruh parameter listrik "
    "merupakan data simulasi, bukan pengukuran lapangan."
)

# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.divider()

    st.title("Control Panel")

    st.markdown("### Informasi Sistem")

    st.write("**Server:** FastAPI")
    st.write("**Database:** MySQL")
    st.write("**Node:** 3 Tower")
    st.write("**Protokol:** HTTP / JSON")
    st.write("**Mode:** Simulasi")
    st.write("**Interval:** 5 detik")
    st.write("**Offline Timeout:** 15 detik")

    st.divider()

    selected_tower = st.selectbox(
        "Pilih Tower",
        ["Semua Tower", "Tower 1", "Tower 2", "Tower 3"]
    )

    data_limit = st.slider(
        "Jumlah riwayat per tower",
        min_value=10,
        max_value=200,
        value=50,
        step=10
    )

    auto_refresh = st.toggle(
        "Auto Refresh",
        value=True
    )

    st.button("Refresh Data")

    st.divider()

    st.caption("Projek Desain Arsitektur Jaringan")

    st.write("Proyek kelompok mahasiswa TMJ")


# ==========================================
# REST API
# ==========================================

def fetch_data(endpoint, params=None):

    response = requests.get(
        f"{API_URL}{endpoint}",
        params=params,
        timeout=5
    )

    response.raise_for_status()

    return response.json()


# ==========================================
# STATUS KOMUNIKASI TOWER
# ==========================================

def get_communication_status(timestamp):

    last_time = pd.Timestamp(timestamp)

    if last_time.tzinfo is not None:
        now = pd.Timestamp.now(tz=last_time.tzinfo)
    else:
        now = pd.Timestamp.now()

    age = (now - last_time).total_seconds()

    if pd.isna(age) or age < 0:
        return "Unknown", None

    if age <= OFFLINE_TIMEOUT:
        return "Online", age

    return "Offline", age


def format_age(seconds):

    if seconds is None:
        return "-"

    seconds = int(seconds)

    if seconds < 60:
        return f"{seconds} detik lalu"

    elif seconds < 3600:
        return f"{seconds // 60} menit lalu"

    elif seconds < 86400:
        return f"{seconds // 3600} jam lalu"

    return f"{seconds // 86400} hari lalu"


# ==========================================
# TOPOLOGI JARINGAN
# ==========================================

def show_topology(tower_states):

    graph = """
    digraph Network {
        rankdir=TB;
        bgcolor="transparent";
        node [
            shape=box,
            style="rounded,filled",
            fontname="Arial",
            fontcolor="white",
            color="#334155",
            fillcolor="#172337",
            margin="0.25,0.15"
        ];
        edge [
            fontname="Arial",
            fontcolor="#94A3B8",
            color="#22D3EE"
        ];
    """

    for tower_id in range(1, 4):

        state = tower_states[tower_id]["status"]

        color = {
            "Online": "#22C55E",
            "Offline": "#EF4444",
            "No Data": "#64748B",
            "Unknown": "#F59E0B"
        }.get(state, "#64748B")

        style = "solid" if state == "Online" else "dashed"

        graph += f"""
        T{tower_id} [
            label="Tower {tower_id}\\n{state}",
            color="{color}"
        ];

        T{tower_id} -> API [
            color="{color}",
            style="{style}",
            label="HTTP POST"
        ];
        """

    graph += """
        API [
            label="FastAPI Server\\n127.0.0.1:8000",
            color="#22D3EE"
        ];

        DB [
            label="MySQL Database\\nPort 3306",
            color="#22D3EE"
        ];

        DASH [
            label="Streamlit Dashboard\\nPort 8501",
            color="#22D3EE"
        ];

        API -> DB [label="SQL", dir=both];
        DASH -> API [label="HTTP GET", dir=both];

        {rank=same; T1; T2; T3;}
        {rank=same; DB; DASH;}
    }
    """

    st.graphviz_chart(graph)

    st.caption(
        "Topologi logis prototipe perangkat lunak. "
        "Ketiga node tower disimulasikan pada komputer lokal."
    )


# ==========================================
# DASHBOARD MONITORING
# ==========================================

@st.fragment(
    run_every=REFRESH_INTERVAL if auto_refresh else None
)
def monitoring_dashboard():

    try:

        latest_data = fetch_data(
            "/api/monitoring/latest"
        )

        tower_ids = (
            [1, 2, 3]
            if selected_tower == "Semua Tower"
            else [int(selected_tower.split()[-1])]
        )

        history_data = []

        for tower_id in tower_ids:

            records = fetch_data(
                "/api/monitoring",
                params={
                    "tower_id": tower_id,
                    "limit": data_limit
                }
            )

            history_data.extend(records)

    except (
        requests.exceptions.RequestException,
        ValueError
    ) as e:

        st.error("API Server Disconnected")

        st.warning(
            "Dashboard tidak dapat mengambil data "
            "dari server. Periksa FastAPI dan MySQL."
        )

        st.caption(str(e))

        return

    latest_df = pd.DataFrame(latest_data)
    history_df = pd.DataFrame(history_data)

    # ======================================
    # ANALISIS STATUS KOMUNIKASI
    # ======================================

    tower_states = {}

    for tower_id in range(1, 4):

        if latest_df.empty:

            tower_states[tower_id] = {
                "status": "No Data",
                "age": None,
                "row": None
            }

            continue

        tower_data = latest_df[
            latest_df["tower_id"] == tower_id
        ]

        if tower_data.empty:

            tower_states[tower_id] = {
                "status": "No Data",
                "age": None,
                "row": None
            }

        else:

            row = tower_data.iloc[0]

            status, age = get_communication_status(
                row["timestamp"]
            )

            tower_states[tower_id] = {
                "status": status,
                "age": age,
                "row": row
            }

    online_count = sum(
        t["status"] == "Online"
        for t in tower_states.values()
    )

    offline_count = sum(
        t["status"] == "Offline"
        for t in tower_states.values()
    )

    no_data_count = sum(
        t["status"] == "No Data"
        for t in tower_states.values()
    )

    online_rows = [
        t["row"]
        for t in tower_states.values()
        if t["status"] == "Online"
    ]

    total_power = sum(
        row["charging_power"]
        for row in online_rows
    )

    low_battery = sum(
        row["status"] == "Low Battery"
        for row in online_rows
    )

    # ======================================
    # SYSTEM OVERVIEW
    # ======================================

    st.markdown("### System Overview")

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric("Tower Online", f"{online_count}/3")
    c2.metric("Tower Offline", offline_count)
    c3.metric("Daya Tower Online", f"{total_power:.2f} W")
    c4.metric("Low Battery", low_battery)
    c5.metric("API Server", "Connected")

    if offline_count > 0:

        st.error(
            f"Peringatan: {offline_count} tower "
            "tidak mengirimkan data terbaru."
        )

    if low_battery > 0:

        st.warning(
            f"Peringatan: {low_battery} tower "
            "mengalami kondisi Low Battery."
        )

    if no_data_count > 0:

        st.info(
            f"{no_data_count} tower belum memiliki data."
        )

    st.divider()

    # ======================================
    # TOWER MONITORING
    # ======================================

    st.markdown("### Tower Monitoring")

    columns = st.columns(3)

    for i in range(1, 4):

        state = tower_states[i]
        row = state["row"]

        with columns[i - 1]:

            with st.container(border=True):

                st.subheader(f"📡 Tower {i}")

                if state["status"] == "Online":
                    st.success("● Online")

                elif state["status"] == "Offline":
                    st.error("● Offline")

                elif state["status"] == "Unknown":
                    st.warning("● Timestamp tidak valid")

                else:
                    st.warning("● No Data")

                if row is None:
                    continue

                st.caption(
                    "Last Communication: "
                    + format_age(state["age"])
                )

                if state["status"] != "Online":

                    st.warning(
                        "Parameter berikut adalah "
                        "data terakhir tersimpan."
                    )

                battery_status = row["status"]

                if battery_status == "Low Battery":
                    st.warning("⚠ Low Battery")

                elif battery_status == "Full":
                    st.success("✓ Full")

                elif battery_status == "Charging":
                    st.info("⚡ Charging")

                else:
                    st.info(str(battery_status))

                st.metric(
                    "Tegangan Baterai",
                    f"{row['battery_voltage']:.2f} V"
                )

                st.metric(
                    "Tegangan Panel Surya",
                    f"{row['pv_voltage']:.2f} V"
                )

                a, b = st.columns(2)

                a.metric(
                    "Arus",
                    f"{row['charging_current']:.2f} A"
                )

                b.metric(
                    "Daya",
                    f"{row['charging_power']:.2f} W"
                )

                st.caption(
                    f"Data terakhir: {row['timestamp']}"
                )

    st.divider()

    # ======================================
    # NETWORK TOPOLOGY
    # ======================================

    st.markdown("### Network Topology")

    show_topology(tower_states)

    st.divider()

    # ======================================
    # NETWORK STATUS
    # ======================================

    st.markdown("### Network Communication Status")

    network_records = []

    for tower_id, state in tower_states.items():

        network_records.append({
            "Node": f"Tower {tower_id}",
            "Protocol": "HTTP / JSON",
            "Status": state["status"],
            "Last Communication": format_age(
                state["age"]
            ),
            "Server": "127.0.0.1:8000"
        })

    st.dataframe(
        pd.DataFrame(network_records),
        hide_index=True,
        use_container_width=True
    )

    st.caption(
        "Status Online/Offline ditentukan berdasarkan "
        "waktu penerimaan data terakhir, bukan pengukuran "
        "koneksi fisik atau latency jaringan."
    )

    st.divider()

    # ======================================
    # GRAFIK MONITORING
    # ======================================

    st.markdown("### Grafik Monitoring")

    if history_df.empty:

        st.warning("Riwayat monitoring belum tersedia.")

        return

    history_df["timestamp"] = pd.to_datetime(
        history_df["timestamp"]
    )

    history_df["Tower"] = (
        "Tower " + history_df["tower_id"].astype(str)
    )

    history_df = history_df.sort_values(
        ["timestamp", "id"]
    )

    colors = {
        "Tower 1": "#22D3EE",
        "Tower 2": "#4ADE80",
        "Tower 3": "#FBBF24"
    }

    def create_chart(parameter, title, unit):

        fig = px.line(
            history_df,
            x="timestamp",
            y=parameter,
            color="Tower",
            title=title,
            color_discrete_map=colors,
            labels={
                "timestamp": "Waktu",
                parameter: unit
            }
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0B1220",
            plot_bgcolor="#172337",
            height=320,
            legend_title_text="Tower",
            margin=dict(l=20, r=20, t=50, b=20)
        )

        return fig

    g1, g2 = st.columns(2)

    with g1:

        st.plotly_chart(
            create_chart(
                "battery_voltage",
                "Tegangan Baterai",
                "Volt (V)"
            ),
            use_container_width=True
        )

        st.plotly_chart(
            create_chart(
                "charging_current",
                "Arus Pengisian",
                "Ampere (A)"
            ),
            use_container_width=True
        )

    with g2:

        st.plotly_chart(
            create_chart(
                "pv_voltage",
                "Tegangan Panel Surya",
                "Volt (V)"
            ),
            use_container_width=True
        )

        st.plotly_chart(
            create_chart(
                "charging_power",
                "Daya Pengisian",
                "Watt (W)"
            ),
            use_container_width=True
        )

    st.divider()

    # ======================================
    # RIWAYAT DATA
    # ======================================

    st.markdown("### Riwayat Data Monitoring")

    display_df = history_df[
        [
            "timestamp",
            "Tower",
            "battery_voltage",
            "pv_voltage",
            "charging_current",
            "charging_power",
            "status"
        ]
    ].copy()

    display_df.columns = [
        "Waktu",
        "Tower",
        "Baterai (V)",
        "Panel Surya (V)",
        "Arus (A)",
        "Daya (W)",
        "Status"
    ]

    display_df = display_df.sort_values(
        "Waktu",
        ascending=False
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    csv = display_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Riwayat CSV",
        data=csv,
        file_name="monitoring_plts.csv",
        mime="text/csv"
    )

    st.caption(
        "Dashboard diperbarui: "
        + datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    )


monitoring_dashboard()

st.divider()

st.caption(
    "PLTS Monitoring System | "
    "Prototipe Akademik | PLTS Simulation"
)
