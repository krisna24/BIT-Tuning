<p align="center">
  <img src="https://img.shields.io/badge/BMW-F--Series-0066B1?style=for-the-badge&logo=bmw&logoColor=white" alt="BMW F-Series"/>
  <img src="https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/PyQt5-GUI-41CD52?style=for-the-badge&logo=qt&logoColor=white" alt="PyQt5"/>
  <img src="https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge" alt="MIT License"/>
</p>

<h1 align="center">🚗 BIT-Tuning</h1>
<h3 align="center"><em>BMW Intelligent Tuning — Open-Source Coding & Diagnostics</em></h3>

<p align="center">
  A professional-grade, open-source alternative to BimmerCode for BMW F-series vehicles.<br/>
  Connect via ENET cable, auto-discover your BMW, and start coding — no license fees, no subscriptions.
</p>

<p align="center">
  <a href="#-features">Features</a> •
  <a href="#%EF%B8%8F-installation">Installation</a> •
  <a href="#-quick-start">Quick Start</a> •
  <a href="#-supported-vehicles">Supported Vehicles</a> •
  <a href="#-contributing">Contributing</a>
</p>

---

## ✨ Features

### 🔌 Auto-Connect (Zero Configuration)
Just plug in your ENET cable and click **Auto Connect** — BIT-Tuning automatically discovers your BMW on the network. No IP address setup needed, just like BimmerCode and Bootmod3.

### ⚙️ Feature Coding (Normal Mode)
User-friendly toggle switches for common modifications:
- 🎬 **Video in Motion** — DVD/TV playback while driving
- 🏎️ **Sport Displays** — Performance gauges and driving mode displays
- 🔢 **Digital Speedometer** — Cluster digital speed readout
- 📱 **Apple CarPlay** — Enable CarPlay (NBT Evo only)
- 💡 **Ambient Lighting** — Interior light configuration
- 🪞 **Auto-Fold Mirrors** — Fold mirrors on lock
- 🔊 **Acoustic Lock** — Sound confirmation on lock/unlock
- 🛣️ **Lane Departure Warning** — ADAS configuration
- ...and **43+ coding parameters** across 6 ECU modules

### 🔧 Expert Mode (Raw Hex)
Full CAFD hex editor for advanced users — view and modify raw coding blocks with hex dump + ASCII display.

### 🔑 FSC Activation Codes
Scan, view, and backup all FSC (Freischaltcode) activation codes:
- Read status of 30+ FSC applications
- Active/Inactive/Error status with visual indicators
- One-click backup to JSON
- Smart filtering based on iDrive version

### 📋 ECU Scanner
- Auto-detect and scan all vehicle ECUs
- Head unit identification (CIC / NBT / NBT Evo)
- Software version readout
- Grid layout with head unit highlighting

### 🔧 Diagnostic Trouble Codes (DTC)
- Read DTCs from individual or all ECUs
- Severity-based color coding (Confirmed / Pending / Active / Stored)
- One-click clear with confirmation

### 💾 Backup & Restore
- Automatic backup before any coding write
- Full vehicle backup (coding + FSC + ECU info)
- JSON format for easy inspection and sharing

### 🎨 Premium UI
- BMW M-Sport inspired dark theme
- Glassmorphism cards and gradient accents
- Smooth micro-animations and glow effects
- Responsive layout with sidebar navigation

---

## 🏗️ Architecture

```
BIT-Tuning/
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
│
├── core/                   # Communication layer
│   ├── hsfz.py            # HSFZ/ENET TCP transport
│   ├── uds.py             # UDS diagnostic protocol
│   ├── connection.py      # Connection lifecycle manager
│   ├── discovery.py       # Auto-discovery (zero-config)
│   └── security.py        # Security access algorithms
│
├── bmw/                    # BMW-specific logic
│   ├── ecu_db.py          # ECU database & FSC definitions
│   ├── coding.py          # CAFD coding engine (43+ params)
│   ├── vehicle.py         # Vehicle scanner & HU detection
│   ├── fsc.py             # FSC activation code manager
│   └── dtc.py             # Diagnostic trouble code manager
│
└── gui/                    # PyQt5 premium UI
    ├── app.py             # Main window & signal routing
    ├── theme.py           # M-Sport dark theme
    ├── widgets.py         # Custom widgets (toggle, cards...)
    ├── dashboard.py       # Home screen + auto-connect
    ├── coding_panel.py    # Coding interface (Normal/Expert)
    ├── fsc_panel.py       # FSC management panel
    ├── dtc_panel.py       # DTC diagnostics panel
    └── ecu_panel.py       # ECU info + backup panel
```

---

## ⚡️ Installation

### Prerequisites
- **Python 3.8+**
- **BMW ENET Cable** (OBD2 to Ethernet) — available on Amazon/AliExpress for ~$20
- **BMW F-Series vehicle** (F01–F36, 2010–2019)

### Setup

```bash
# Clone the repository
git clone https://github.com/krisna24/BIT-Tuning.git
cd BIT-Tuning

# Install dependencies
pip install -r requirements.txt

# Launch
python main.py
```

### macOS
```bash
pip3 install PyQt5
python3 main.py
```

### Windows
```bash
pip install PyQt5
python main.py
```

### Linux (Ubuntu/Debian)
```bash
sudo apt install python3-pyqt5
python3 main.py
```

---

## 🚀 Quick Start

1. **Connect ENET cable** to your BMW's OBD2 port and your computer's Ethernet
2. **Turn ignition ON** (engine doesn't need to be running)
3. **Launch BIT-Tuning**: `python3 main.py`
4. **Click "🚗 Auto Connect"** — the app will find your BMW automatically
5. **Start coding!** Navigate to Coding, FSC, or DTCs panel

> **💡 Tip:** If auto-connect doesn't find your car, check that your network adapter shows a `169.254.x.x` IP address (link-local), which means the ENET cable is properly connected.

---

## 🚗 Supported Vehicles

### Head Units
| Head Unit | iDrive | Address | Status |
|-----------|--------|---------|--------|
| **CIC** | 3.x | 0x60 | ✅ Supported |
| **NBT** | 4.x | 0x63 | ✅ Supported |
| **NBT Evo** | 5+/6 | 0x63 | ✅ Supported |

### F-Series Models
| Series | Models | Years |
|--------|--------|-------|
| 3 Series | F30, F31, F34, F35 | 2012–2019 |
| 4 Series | F32, F33, F36 | 2014–2020 |
| 5 Series | F10, F11, F07 | 2010–2017 |
| 6 Series | F12, F13, F06 | 2011–2018 |
| 7 Series | F01, F02 | 2009–2015 |
| X1/X2 | F48, F39 | 2016–2022 |
| X3/X4 | F25, F26 | 2011–2018 |
| X5/X6 | F15, F16 | 2014–2019 |

---

## 🧩 Coding Parameters

### ECU Coverage
| ECU | Address | Parameters | Description |
|-----|---------|------------|-------------|
| HU_NBT | 0x63 | 15 | Head Unit (NBT/Evo) |
| HU_CIC | 0x60 | 8 | Head Unit (CIC) |
| KOMBI | 0x70 | 7 | Instrument Cluster |
| BDC | 0x40 | 7 | Body Domain Controller |
| FRM | 0x18 | 3 | Footwell Module |
| KAFAS | 0x5D | 3 | Camera-based ADAS |

### Safety Levels
- 🟢 **Low Risk** — Cosmetic/comfort changes (display options, sounds)
- 🟡 **Medium Risk** — Feature activation (VIM, sport displays)
- 🔴 **High Risk** — Safety-related modifications (ADAS, braking)

---

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

### Areas for Contribution
- **🚗 More Coding Parameters** — Add FDL-based parameters for other ECUs
- **📱 G-Series Support** — Extend protocol support for G20, G30, etc.
- **🔐 Security Access** — Implement additional SA algorithms
- **🌍 Translations** — Localize the UI for different languages
- **📖 Documentation** — Vehicle-specific coding guides
- **🧪 Testing** — Test on different F-series models and report results

### How to Contribute
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit your changes: `git commit -m 'Add my feature'`
4. Push to the branch: `git push origin feature/my-feature`
5. Open a Pull Request

### Reporting Issues
- Include your BMW model, year, and head unit type
- Attach the `bimmertools.log` file
- Describe expected vs actual behavior

---

## ⚠️ Disclaimer

> **USE AT YOUR OWN RISK.** This software modifies vehicle ECU configuration data. Incorrect modifications can cause vehicle malfunctions or void your warranty. Always create a backup before making changes. The authors are not responsible for any damage caused by the use of this software.

This tool is intended for **educational and personal use only**. Always ensure modifications comply with local laws and regulations.

---

## 📜 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- BMW F-series diagnostic protocol documentation
- [PyQt5](https://www.riverbankcomputing.com/software/pyqt/) for the GUI framework
- BMW coding community for parameter research
- ENET diagnostic cable standardization

---

<p align="center">
  <strong>Made with ❤️ for the BMW community</strong><br/>
  <em>BIT-Tuning — BMW Intelligent Tuning</em>
</p>
