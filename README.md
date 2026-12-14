# OfflineDisasterNetwork
# 📡 Offline Disaster Communication Network

A Python-based emergency communication system that uses **Multi-Hop Networking** to deliver messages between devices without relying on internet or cellular connectivity.

### ✨ Features
- 📩 Offline message transmission
- 🔗 Multi-hop communication
- 🔄 Alternative route selection
- ⚡ Node failure handling
- 📊 Interactive network dashboard
- 📝 Message delivery logs

### 🛠️ Technologies
Python • Streamlit • NetworkX • Matplotlib • JSON • CSV

### 🔄 How It Works

**Normal Route:** A → B → C → D

**Alternative Route:** A → B → D

Messages are forwarded through intermediate devices until they reach the destination.

### 🚀 Run the Project

```bash
git clone https://github.com/manasvimuthappa/OfflineDisasterNetwork.git
cd OfflineDisasterNetwork
pip install streamlit networkx matplotlib
```

Run the four device scripts in separate terminals, then launch the dashboard:

```bash
streamlit run dashboard/app.py
```

### 👩‍💻 Developed By

- M Nandini
- Manaswi Muthappa K
- Piyush Peethambara K

**Department of Computer Science and Engineering**

---
*Connecting people when networks fail.*
