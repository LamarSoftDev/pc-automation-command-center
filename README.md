# PC Automation Command Center

Multi-threaded **Java Swing** desktop GUI application that orchestrates modular **Python** workstation automation and system-health scripts via `ProcessBuilder`, packaged as a standalone native Windows executable using `jpackage`.

## Overview

Built to streamline routine workstation maintenance and system diagnostics on Windows, PC Automation Command Center bridges a responsive Java desktop interface with modular Python automation scripts. Background `SwingWorker` tasks execute Python processes asynchronously via `ProcessBuilder` while streaming live `stdout`/`stderr` output directly into the GUI console without freezing the UI.

## Key Features

- **Multi-Threaded Process Orchestration:** Executes Python scripts asynchronously via `java.lang.ProcessBuilder` and `SwingWorker`, disabling action buttons while a task is active to prevent overlapping runs.
- **Real-Time Console Output Streaming:** Captures and streams unbuffered (`-u`) `stdout` and `stderr` output from child Python processes directly into a scrollable GUI console pane.
- **Modular Python Automation Suite:**
  - **File Organizer (`scripts/cleanup.py`):** Sorts `~/Downloads` and `~/Documents` into category subfolders with case-insensitive & multi-part (`.tar.gz`) extension matching, collision-safe file renaming (`name (1).ext`), locked-file error handling, and `--dry-run` preview support.
  - **System Health Telemetry (`scripts/system_health.py`):** Reports CPU, RAM, `C:\` disk usage, and cumulative network sent/received MB (uses `psutil` with a zero-dependency Windows `ctypes`/`netstat` fallback).
- **Native Windows Executable Packaging:** Bundles the compiled JAR, `scripts/`, and a custom Java runtime image into a standalone Windows application via JDK `jpackage` (`build-scripts/build-windows.ps1`) so end users do not need a pre-installed JDK.

## Screenshots

### Main Window
![PC Automation Command Center main window](docs/screenshots/gui-home.png)

### Live Execution Console
| Sort Downloads | Sort Documents |
| --- | --- |
| ![Sort Downloads execution output](docs/screenshots/sort-downloads.png) | ![Sort Documents execution output](docs/screenshots/sort-documents.png) |

### System Health Telemetry
![Check Health execution output](docs/screenshots/check-health.png)

## Architecture & Project Structure

```text
pc-automation-command-center/
├── src/                    # Java Swing GUI, SwingWorker & ProcessBuilder orchestration
├── scripts/                # Modular Python system-health & file-organization scripts
├── tests/                  # Python unit tests (unittest)
├── build-scripts/          # jpackage packaging script for Windows executable builds
├── docs/
│   └── screenshots/        # Desktop GUI & live execution console screenshots
├── requirements.txt        # Python dependencies for automation modules
└── README.md
```

## Technology Stack

- **Desktop GUI & Orchestration:** Java (JDK 17+, tested with JDK 27), Java Swing, `SwingWorker`, `ProcessBuilder`
- **Automation Engine:** Python 3.10+ (`psutil`, `ctypes`, `subprocess`, `shutil`, `pathlib`, `argparse`)
- **Packaging & Distribution:** JDK `jpackage` (standalone Windows `.exe` app-image, with optional `exe`/`msi` installer support via WiX Toolset)

## Local Setup & Build

1. **Clone the repository**
   ```powershell
   git clone https://github.com/LamarSoftDev/pc-automation-command-center.git
   cd pc-automation-command-center
   ```

2. **Install Python dependencies**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. **Compile and run the Java Swing application**
   ```powershell
   javac -d out src\AutomationApp.java
   java -cp out AutomationApp
   ```

4. **Run the Python unit tests**
   ```powershell
   python -m unittest discover -s tests -v
   ```

5. **Package into a Windows executable (optional)**
   ```powershell
   .\build-scripts\build-windows.ps1
   ```
   This generates a standalone application image at `dist\PC Automation Command Center\PC Automation Command Center.exe`. To build an installer (`exe` or `msi`, requires [WiX Toolset](https://wixtoolset.org/)):
   ```powershell
   .\build-scripts\build-windows.ps1 -PackageType exe
   ```

## Author

**Greg Lamar** — Software Engineer | IT Support Specialist
- GitHub: [@LamarSoftDev](https://github.com/LamarSoftDev)
- LinkedIn: [linkedin.com/in/lamarjr11](https://www.linkedin.com/in/lamarjr11)
