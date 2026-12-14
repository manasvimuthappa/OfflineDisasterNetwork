import streamlit as st
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import subprocess
import os
import json

st.set_page_config(
    page_title="Disaster Communication Network",
    page_icon="📡",
    layout="wide"
)

ROOT = os.path.dirname(os.path.dirname(__file__))

HISTORY_FILE = os.path.join(ROOT, "message_history.csv")

BATTERY_FILE = os.path.join(
    ROOT, "network", "battery_status.json"
)


# CUSTOM CSS
st.markdown("""
<style>
.stApp {
    background-color: #101010;
    color: white;
}

h1, h2, h3 {
    color: #ff8c00 !important;
}

div[data-testid="stMetric"] {
    background-color: #202020;
    padding: 15px;
    border-radius: 10px;
    border-bottom: 3px solid #ff8c00;
}

.stButton>button {
    background-color: #ff8c00;
    color: black;
    border-radius: 8px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)


# TITLE
st.title("📡 OFFLINE DISASTER COMMUNICATION NETWORK")
st.markdown("### Emergency Multi-Hop Network Monitoring System")

st.markdown("---")


# DEVICE MONITORING
def check_device(port):

    command = (
        f"(Get-NetTCPConnection -State Listen "
        f"-LocalPort {port} -ErrorAction SilentlyContinue) -ne $null"
    )

    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", command],
        capture_output=True,
        text=True
    )

    return (
        "Online"
        if result.stdout.strip().lower() == "true"
        else "Offline"
    )


st.header("🖥️ Device Monitoring")

devices = {
    "Device A": None,
    "Device B": 5002,
    "Device C": 5003,
    "Device D": 5004
}

cols = st.columns(4)
device_status = {}

for (name, port), col in zip(devices.items(), cols):

    status = "Online" if port is None else check_device(port)

    device_status[name] = status

    with col:

        if status == "Online":
            st.success(f"🟢 {name}")
        else:
            st.error(f"🔴 {name}")

        st.metric("Status", status)


st.markdown("---")


# BATTERY MONITORING
st.header("🔋 Device Battery Monitoring")

try:

    with open(BATTERY_FILE, "r") as file:
        battery_data = json.load(file)

    cols = st.columns(4)

    for device, col in zip(["A", "B", "C", "D"], cols):

        battery = max(0, min(100, int(battery_data[device])))

        with col:

            st.subheader(f"Device {device}")

            st.metric("Remaining Battery", f"{battery}%")

            st.progress(battery)

            if battery > 50:
                st.success("🟢 Battery Healthy")

            elif battery > 20:
                st.warning("🟡 Low Battery")

            else:
                st.error("🔴 Critical Battery")

except (FileNotFoundError, KeyError, ValueError, json.JSONDecodeError):

    st.error("Unable to read battery information.")


if st.button("🔋 Reset All Batteries to 100%"):

    with open(BATTERY_FILE, "w") as file:

        json.dump(
            {"A": 100, "B": 100, "C": 100, "D": 100},
            file,
            indent=4
        )

    st.success("All batteries reset successfully!")

    st.rerun()


st.markdown("---")


# NETWORK TOPOLOGY
st.header("🌐 Network Topology")

G = nx.DiGraph()

G.add_edges_from([
    ("A", "B"),
    ("B", "C"),
    ("C", "D"),
    ("B", "D")
])

positions = {
    "A": (0, 1),
    "B": (1, 1),
    "C": (2, 2),
    "D": (3, 1)
}

fig, ax = plt.subplots(figsize=(7, 3))

node_colors = [
    "green" if device_status["Device " + node] == "Online"
    else "red"
    for node in G.nodes()
]

nx.draw(
    G,
    positions,
    with_labels=True,
    node_color=node_colors,
    node_size=300,
    font_size=12,
    font_weight="bold",
    font_color="black",
    edge_color="black",
    arrows=True,
    arrowsize=20,
    width=2,
    ax=ax
)

ax.set_title(
    "Multi-Hop Communication Network",
    color="black",
    fontsize=15,
    pad=15
)

fig.patch.set_facecolor("white")
ax.set_facecolor("white")

plt.tight_layout(pad=1.5)

st.pyplot(fig, width="content")

plt.close(fig)

st.caption("🟢 Online | 🔴 Offline")


st.markdown("---")


# MESSAGE HISTORY
st.header("📨 Emergency Message History")

if os.path.exists(HISTORY_FILE):

    df = pd.read_csv(HISTORY_FILE)

    if not df.empty:

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        total = len(df)

        delivered = len(
            df[df["Status"] == "DELIVERED"]
        )

        failed = len(
            df[df["Status"] == "FAILED"]
        )

        sos_count = (
            len(df[df["Priority"] == "SOS"])
            if "Priority" in df.columns else 0
        )

        broadcast_count = (
            len(df[df["Delivery Type"] == "BROADCAST"])
            if "Delivery Type" in df.columns else 0
        )

        success_rate = (
            delivered / total * 100
            if total > 0 else 0
        )

        st.markdown("---")

        st.header("📊 Network Statistics")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Messages", total)
        c2.metric("Delivered", delivered)
        c3.metric("Failed", failed)
        c4.metric("Success Rate", f"{success_rate:.1f}%")

        c5, c6 = st.columns(2)

        c5.metric("SOS Messages", sos_count)
        c6.metric("Broadcast Messages", broadcast_count)

    else:

        st.info("No messages recorded yet.")

else:

    st.info("Message history file not found.")


st.markdown("---")


if st.button("🔄 Refresh Dashboard"):
    st.rerun()


st.markdown(
    "<center>Offline Disaster Communication Network | CSE Project</center>",
    unsafe_allow_html=True
)