# PC Automation Command Center ⚙️

Multi-threaded **Java Swing** desktop GUI application that orchestrates modular **Python** system-health, diagnostics, and workstation automation scripts via `ProcessBuilder`, packaged as a standalone native Windows executable using **`jpackage`**.

## Overview

Built to streamline routine IT diagnostics and workstation maintenance, PC Automation Command Center bridges a responsive Java desktop interface with modular Python automation scripts. Background worker threads (`SwingWorker`) execute Python processes asynchronously via `ProcessBuilder` while streaming live stdout/stderr execution logs directly into the GUI without freezing the UI.

## Key Features

- **Multi-Threaded Process Orchestration:** Executes Python scripts asynchronously via `java.lang.ProcessBuilder` and `SwingWorker` to maintain a responsive UI during heavy system scans.
- **Real-Time Console Output Streaming:** Captures and displays live stdout and stderr logs from child Python processes inside a scrollable GUI terminal pane.
- **Modular Python Automation Suite:** Decoupled Python scripts for system health telemetry, disk/cache cleanup, network diagnostics, and hardware checks—allowing new tasks to be added without recompiling the core Java GUI.
- **Native Windows Executable Packaging:** Bundled with a custom runtime image into a standalone `.exe` installer/application via JDK `jpackage` so end users do not need a pre-installed JDK.

## Architecture & Project Structure

```text
pc-automation-command-center/
├── src/                    # Java Swing GUI, SwingWorker & ProcessBuilder orchestration
├── scripts/                # Modular Python system-health & maintenance scripts
├── build-scripts/          # jpackage packaging scripts for Windows executable builds
├── docs/
│   └── screenshots/        # Desktop GUI & live execution console screenshots
├── requirements.txt        # Python dependencies for automation modules
└── README.md
```

## Technology Stack

- **Desktop GUI & Orchestration:** Java 21, Java Swing, `SwingWorker`, `ProcessBuilder`
- **Automation Engine:** Python 3.12 (`psutil`, `subprocess`, `shutil`, `platform`)
- **Packaging & Distribution:** JDK `jpackage` (standalone Windows `.exe`)

## Local Setup & Build

1. **Clone the repository**
   ```bash
   git clone [https://github.com/LamarSoftDev/pc-automation-command-center.git](https://github.com/LamarSoftDev/pc-automation-command-center.git)
   cd pc-automation-command-center
   ```

2. **Install Python dependencies**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate      # On macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Compile and run the Java Swing application**
   ```bash
   javac -d out src/*.java
   java -cp out Main
   ```

4. **Package into a Windows executable (optional)**
   Run the packaging script inside `build-scripts/` using JDK `jpackage` to generate the standalone `.exe`.

## Author

**Greg Lamar**  
Software Engineer | IT Support Specialist  
- GitHub: [@LamarSoftDev](https://github.com/LamarSoftDev)
- LinkedIn: [linkedin.com/in/lamarjr11](https://linkedin.com/in/lamarjr11)