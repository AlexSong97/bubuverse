
# Bubuverse

A lightweight, interactive desktop pet application for Windows, featuring animated characters, relationship simulation, virtual pet care, furniture customization, study companionship, and persistent game progression.

Built with Python, PySide6, and SQLite, Bubuverse combines desktop application development, event-driven programming, state management, resource optimization, and Windows system integration into a standalone application.

![Python](https://img.shields.io/badge/Python-3.10-3776AB?logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/PySide6-Qt6-41CD52?logo=qt&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows-0078D4)
![Version](https://img.shields.io/badge/Version-1.0.0-blue)
![Status](https://img.shields.io/badge/Status-Release%20Candidate-orange)

---

## Overview

Bubuverse is a standalone desktop pet application featuring two animated characters, Bubu and Dudu.

Unlike traditional desktop widgets, the application provides an interactive virtual environment in which characters can move independently, interact with each other, respond to user actions, develop relationships, and participate in daily activities.

The project was developed as both a personal creative project and a practical exploration of desktop software engineering, with an emphasis on modular architecture, application lifecycle management, persistent storage, performance, and user experience.

The application operates locally, requires no backend server, and does not depend on cloud services.

---

## Project Highlights

| Category | Implementation |
|---|---|
| Desktop Framework | Python and PySide6 |
| Application Architecture | Modular, event-driven architecture |
| Database | SQLite |
| Animated Characters | 2 |
| Individual Character Animations | 30 GIF assets |
| Couple Animations | 40 GIF assets |
| Total Animation Assets | 70 |
| Food Items | 30 |
| Furniture Items | 28 |
| Furniture Collections | 9 |
| Couple Dialogue Scenes | 60 |
| Study and Couple Dialogue Lines | 480 |
| Application Language | Simplified Chinese |
| Platform | Windows x64 |
| Distribution | Standalone EXE and Windows installer |
| Audio | Fully silent |
| Runtime Connectivity | Offline |

---

## Features

### Interactive Desktop Pets

- Two independently animated desktop characters.
- Autonomous walking and idle behavior.
- Drag-and-drop interaction.
- Gravity-based falling behavior.
- Screen boundary detection.
- Character direction and movement control.
- Adjustable character sizes.
- Always-on-top desktop display.
- Transparent, frameless character windows.
- Context-sensitive dialogue bubbles.
- Independent character behavior and animation states.

### Virtual Pet Care

- Food purchasing and inventory management.
- Individual and simultaneous feeding.
- Character-specific food preferences.
- Hunger, energy, mood, and cleanliness management.
- Bathing and resting interactions.
- Daily check-in rewards.
- Virtual currency management.
- Persistent care history.
- Context-aware character responses.

### Personalized Food System

The application includes 30 food items with different prices, effects, categories, and character preferences.

Bubu and Dudu have distinct personalities and respond differently to food choices.

The food system includes:

- Character-specific favorite foods.
- Categorized food selection.
- Inventory quantity management.
- Personalized feeding dialogue.
- Preference-based mood bonuses.
- Currency and inventory validation.

### Furniture and Home System

- 28 furniture items.
- 9 themed furniture collections.
- Furniture purchasing and ownership management.
- Desktop furniture placement.
- Furniture visibility management.
- Proximity-based character interactions.
- Shared furniture activities.
- Persistent furniture ownership and placement.
- Personalized furniture preferences.

### Relationship and Couple Interaction System

Bubu and Dudu can interact autonomously through a dedicated relationship simulation system.

Supported interactions include:

- Hugging and kissing.
- Holding hands.
- Cuddling.
- Playing and chasing.
- Sharing meals.
- Cooking together.
- Watching television.
- Giving gifts.
- Comforting each other.
- Apologizing and reconciling.
- Sleeping together.
- Playful arguments and teasing.

The system includes 40 dedicated couple animations and 60 structured dialogue scenes.

Interaction scheduling considers character availability, distance, current behavior, environmental conditions, and interaction cooldowns.

The application also supports manually triggered couple interactions and safe restoration of individual character states after shared animations.

### Study Companion

The study companion system provides supportive messages and scheduled reminders during study sessions.

Features include:

- Manual study sessions.
- Optional automatic study activity detection.
- Configurable study-related keywords.
- Study encouragement messages.
- Hydration reminders.
- Break reminders.
- Stretching reminders.
- Meal reminders.
- Late-night study reminders.
- Character-based supportive conversations.
- Fullscreen-aware notification behavior.

Automatic activity detection is optional and operates locally using foreground application information.

The application does not require uploading browsing activity or study information to an external service.

### Progression System

- Character experience and progression.
- Level-based growth.
- Relationship development.
- Achievement tracking.
- Daily activity rewards.
- Persistent virtual currency.
- Long-term game state management.

### Personalization

- Individual character size configuration.
- Always-on-top settings.
- Environment detection settings.
- Fullscreen behavior configuration.
- Windows startup configuration.
- Personalized dialogue content.
- Private relationship configuration support.
- Chinese-language settings interface.

### Environment Awareness

The application adapts its behavior to the desktop environment.

- Fullscreen application detection.
- Automatic hiding during fullscreen activity.
- Character restoration after fullscreen activity.
- Idle detection.
- Automatic resting behavior.
- Battery-aware environment handling.
- Interaction interruption and recovery.
- Background resource management.

### Windows Integration

- System tray integration.
- Desktop shortcuts.
- Start menu shortcuts.
- Optional startup with Windows.
- Application icon.
- Standalone Windows executable.
- Chinese-language installation wizard.
- Windows application uninstall support.

---

## System Architecture

Bubuverse uses a modular architecture that separates presentation, character behavior, interaction scheduling, persistence, and operating system integration.

```mermaid
flowchart TD
    A[Application Entry Point] --> B[Application Manager]

    B --> C[Desktop Pet Windows]
    B --> D[Game Systems]
    B --> E[Environment Manager]
    B --> F[Settings and System Tray]

    C --> G[Animation Engine]
    C --> H[Physics Engine]
    C --> I[Behavior Engine]
    C --> J[Dialogue Bubbles]

    D --> K[Pet Care System]
    D --> L[Furniture System]
    D --> M[Relationship System]
    D --> N[Study Companion]
    D --> O[Progression System]

    K --> P[Persistence Layer]
    L --> P
    M --> P
    O --> P
    F --> P

    P --> Q[(SQLite Database)]
    P --> R[Local Backups]

    E --> S[Windows System APIs]
    F --> S
```

### Presentation Layer

Responsible for desktop pet windows, settings interfaces, dialogue bubbles, furniture display, and user-facing controls.

Implemented using PySide6 widgets, Qt signals, timers, and window management APIs.

### Behavior Layer

Controls autonomous character movement, animation selection, character needs, and responses to user interactions.

Behavior states are coordinated with physics and animation systems to prevent incompatible actions from running simultaneously.

### Interaction Layer

Coordinates shared character activities, furniture interactions, relationship events, and study-related conversations.

Availability checks, cooldowns, and interruption handling are used to manage competing interactions.

### Persistence Layer

Manages local game state, configuration, progression, inventory, furniture ownership, and backup operations.

SQLite provides structured and persistent local storage without requiring an external database server.

### System Integration Layer

Handles Windows-specific functionality, including foreground window detection, fullscreen awareness, startup registration, and application lifecycle management.

---

## Technical Implementation

### Event-Driven Programming

The application uses Qt signals, slots, and timers to coordinate independent subsystems.

Rather than implementing a single blocking game loop, Bubuverse distributes responsibilities across multiple event-driven components.

This approach supports:

- Responsive desktop interaction.
- Independent character behavior.
- Scheduled dialogue events.
- Periodic game state updates.
- Environment monitoring.
- Automatic persistence.
- Controlled application shutdown.

### Character State Management

Character behavior is coordinated through explicit runtime states.

```mermaid
stateDiagram-v2
    [*] --> Idle

    Idle --> Walking
    Walking --> Idle

    Idle --> Dragging
    Walking --> Dragging
    Dragging --> Falling
    Falling --> Idle

    Idle --> Eating
    Eating --> Idle

    Idle --> Bathing
    Bathing --> Idle

    Idle --> Sleeping
    Sleeping --> Idle

    Idle --> CoupleInteraction
    CoupleInteraction --> Idle

    Idle --> FurnitureInteraction
    FurnitureInteraction --> Idle
```

The diagram illustrates the conceptual character lifecycle. Individual runtime states are managed across the physics, behavior, and interaction subsystems.

State coordination helps prevent animation conflicts and ensures that characters can return to normal behavior after temporary interactions.

### Interaction Scheduling

Multiple systems may attempt to control character behavior at the same time.

Bubuverse uses availability checks and interaction guards to coordinate:

- Autonomous movement.
- Character dialogue.
- User dragging.
- Couple interactions.
- Furniture activities.
- Study reminders.
- Fullscreen transitions.
- Automatic resting.

Shared animations temporarily suspend individual character behavior and restore the original character states when the interaction completes or is interrupted.

### Animation Rendering

The animation system uses Qt's QMovie and QLabel components to render GIF-based character animations.

Implemented optimizations include:

- Animation state reuse.
- Avoidance of unnecessary animation reloads.
- Frame and direction caching.
- Animation scaling.
- Controlled animation playback.
- Pausing animations when character windows are hidden.
- Resource cleanup when animations are replaced.
- Procedural fallback rendering for unavailable assets.

### Persistence and Data Management

The application uses SQLite to store persistent game data.

The persistence system supports:

- Local database initialization.
- Game state serialization.
- Periodic automatic saving.
- State restoration on startup.
- Legacy JSON save migration.
- Local database backups.
- Backup retention management.
- Offline progression calculations.
- Configuration validation.

Game data is stored independently of the application installation directory.

### Application Lifecycle Management

The application includes coordinated startup and shutdown behavior.

Responsibilities include:

- Initializing application resources.
- Restoring persistent game state.
- Starting character and environment systems.
- Managing application timers.
- Interrupting active interactions during shutdown.
- Saving game progress.
- Releasing animation resources.
- Closing desktop windows.
- Removing system tray resources.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.10 | Application logic |
| PySide6 | Desktop GUI framework |
| Qt Widgets | User interfaces |
| Qt Signals and Slots | Event-driven communication |
| QTimer | Scheduled behavior and periodic updates |
| QMovie | GIF animation rendering |
| SQLite | Persistent local storage |
| JSON | Configuration and state serialization |
| ctypes | Windows API integration |
| psutil | Process and resource monitoring |
| PyInstaller | Standalone executable packaging |
| Inno Setup | Windows installer generation |
| PowerShell | Build automation and development workflows |
| Git | Version control |
| GitHub | Source code hosting |

---

## Project Structure

The following is a simplified overview of the project structure.

```text
bubuverse/
│
├── main.py
├── build.ps1
├── installer.iss
├── requirements.txt
├── README.md
├── .gitignore
│
├── assets/
│   ├── bubuverse.ico
│   └── animations/
│       ├── bubu/
│       ├── dudu/
│       └── couple/
│
├── src/
│   ├── config.py
│   ├── manager.py
│   ├── pet.py
│   ├── physics.py
│   ├── behavior.py
│   ├── animation.py
│   ├── animation_config.py
│   ├── asset_manager.py
│   ├── procedural_animation.py
│   ├── bubble.py
│   ├── interaction.py
│   ├── environment.py
│   │
│   ├── food.py
│   ├── life.py
│   ├── care_window.py
│   │
│   ├── home.py
│   ├── home_manager.py
│   ├── furniture_interaction.py
│   │
│   ├── couple_manager.py
│   ├── couple_engine.py
│   ├── couple_session.py
│   ├── couple_controller.py
│   ├── couple_animation.py
│   ├── couple_bubble.py
│   ├── couple_dialogues.py
│   ├── couple_guard.py
│   │
│   ├── study_manager.py
│   ├── study_engine.py
│   ├── study_config.py
│   ├── study_detector.py
│   ├── study_dialogues.py
│   ├── study_window.py
│   │
│   ├── settings.py
│   ├── settings_window.py
│   ├── settings_manager.py
│   ├── settings_config.py
│   ├── startup.py
│   ├── system_api.py
│   │
│   ├── database.py
│   ├── repository.py
│   ├── migration.py
│   ├── backup.py
│   ├── storage.py
│   ├── persistence.py
│   ├── persistence_manager.py
│   │
│   ├── growth_window.py
│   ├── love_config.py
│   ├── love_engine.py
│   ├── love_manager.py
│   └── love_window.py
│
└── docs/
    └── love.example.json
```

---

## Performance

Bubuverse was designed to remain lightweight while running continuously alongside other desktop applications.

Performance optimizations focus on reducing unnecessary rendering, limiting repeated resource allocation, coordinating timers, and pausing inactive animations.

### Runtime Benchmark

A 10-minute local stability test was conducted on the development machine.

| Metric | Result |
|---|---:|
| Test Duration | 10 minutes |
| Sampling Interval | 5 seconds |
| Total Samples | 120 |
| Logical CPU Cores | 22 |
| Average Normalized CPU Usage | 0.19% |
| Peak Normalized CPU Usage | 0.47% |
| Average Process Memory | 128.12 MB |
| Peak Process Memory | 140.29 MB |
| Initial Memory | 139.07 MB |
| Final Memory | 119.75 MB |
| Net Memory Change | -19.32 MB |
| Completed Couple Interactions | 7 |
| Application Crashes | 0 |

The measurements include the application process and its detected child processes.

CPU usage is normalized against the total logical CPU capacity of the test machine.

The results represent a local development benchmark and should not be interpreted as guaranteed performance across all hardware configurations or as proof of long-term memory leak freedom.

### Build Metrics

| Metric | Result |
|---|---:|
| Application Version | 1.0.0 |
| Target Architecture | Windows x64 |
| Uncompressed Application Size | 123.56 MB |
| Compressed Installer Size | 43.26 MB |
| Packaged Application Files | 281 |
| Packaged Animation Assets | 70 |
| Installer Compilation Time | 27.875 seconds |
| Save File Privacy Scan | Passed |

---

## Installation

### Windows Installer

Bubuverse is packaged as a standalone Windows application using PyInstaller and Inno Setup.

The installer is named:

```text
Bubuverse_Setup.exe
```

Once the release is published, the installer will be available through the repository's [Releases](https://github.com/AlexSong97/bubuverse/releases) page.

Installation steps:

1. Download the Windows installer.
2. Run `Bubuverse_Setup.exe`.
3. Follow the Chinese-language installation wizard.
4. Choose whether to create a desktop shortcut.
5. Complete the installation.
6. Launch Bubuverse.

Python and additional development tools are not required for the packaged application.

The default installation directory is:

```text
%LOCALAPPDATA%\Programs\Bubuverse\
```

The installer uses per-user installation and does not require administrator privileges under the default configuration.

### System Requirements

- Windows 10 or Windows 11, 64-bit.
- A graphical desktop environment.
- Sufficient disk space for the application and local save data.

Compatibility across different Windows versions and hardware configurations remains subject to release testing.

---

## Running from Source

### Prerequisites

- Python 3.10.
- Git.
- Windows PowerShell.
- Required animation assets.

### Clone the Repository

```powershell
git clone https://github.com/AlexSong97/bubuverse.git

cd bubuverse
```

### Create a Virtual Environment

```powershell
python -m venv .venv
```

### Activate the Virtual Environment

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned

.\.venv\Scripts\Activate.ps1
```

### Install Dependencies

```powershell
python -m pip install --upgrade pip

python -m pip install -r requirements.txt
```

### Run the Application

```powershell
python main.py
```

Alternatively, run the virtual environment interpreter directly:

```powershell
.\.venv\Scripts\python.exe main.py
```

---

## Keyboard Shortcuts

| Shortcut | Function |
|---|---|
| Ctrl + G | Game interface |
| Ctrl + H | Furniture and home interface |
| Ctrl + J | Growth and progression interface |
| Ctrl + K | Couple interaction controls |
| Ctrl + L | Personal relationship interface |
| Ctrl + S | Settings center |
| Ctrl + T | Study companion |

Additional application controls are available through the Windows system tray menu.

---

## Building the Application

### Build the Standalone Executable

Install PyInstaller if it is not already available:

```powershell
python -m pip install pyinstaller
```

Run the build script:

```powershell
.\build.ps1
```

The build script performs:

1. Python syntax validation.
2. Dependency validation.
3. Individual animation asset checks.
4. Couple animation asset checks.
5. Application icon validation.
6. PyInstaller executable generation.
7. Packaged resource verification.
8. Save file privacy scanning.
9. Build size and file count reporting.

The executable is generated at:

```text
dist/Bubuverse/Bubuverse.exe
```

Bubuverse uses PyInstaller's one-directory distribution format.

The executable must remain alongside its bundled `_internal` directory.

### Build the Windows Installer

Install Inno Setup:

```powershell
winget install --id JRSoftware.InnoSetup -e
```

The installer configuration requires the Simplified Chinese language file:

```text
ChineseSimplified.isl
```

Ensure that the language file is available in the Inno Setup `Languages` directory.

Compile the installer using the Inno Setup compiler:

```powershell
$Compiler = Join-Path $env:LOCALAPPDATA "Programs\Inno Setup 6\ISCC.exe"

& $Compiler ".\installer.iss"
```

Adjust the compiler path if Inno Setup is installed in a different location.

The resulting installer is generated at:

```text
dist/installer/Bubuverse_Setup.exe
```

---

## Save Data and Privacy

Bubuverse stores player data locally in a dedicated application data directory.

```text
%LOCALAPPDATA%\Bubuverse\
│
├── bubuverse.db
├── life.json
└── backups/
```

The legacy JSON file may exist on installations that have migrated from an earlier storage format.

Stored data may include:

- Virtual currency.
- Food inventory.
- Furniture ownership.
- Character statistics.
- Character progression.
- Relationship progression.
- Achievement information.
- Application preferences.
- Local game backups.

### Save Isolation

Game data is separated from application binaries and source code.

This design allows:

- Independent player profiles on separate Windows user accounts.
- Fresh game initialization for new players.
- Application updates without intentionally replacing player saves.
- Local backup and recovery.
- Distribution without including developer test saves.

### Privacy Design

- No required user account.
- No required cloud database.
- No required external backend.
- No intentional telemetry or analytics collection.
- Local game state storage.
- Optional local study activity detection.
- Private configuration excluded from the public repository.
- Developer save files excluded from release packaging.

The release build includes a filename- and path-based scan for common private save files.

This scan is an additional safeguard rather than a comprehensive security audit.

---

## Testing and Validation

The development workflow includes functional, integration, persistence, and performance testing.

### Validation Areas

- Character animation playback.
- Autonomous movement.
- Drag-and-drop behavior.
- Character state transitions.
- Food purchasing and inventory updates.
- Furniture placement.
- Relationship interactions.
- Dialogue scheduling.
- Study companion behavior.
- Fullscreen interruption and recovery.
- Database initialization.
- Save restoration.
- Local backup creation.
- Fresh save initialization.
- Dependency integrity.
- Animation asset completeness.
- Standalone executable packaging.
- Windows installer compilation.

### Syntax Validation

```powershell
python -m compileall -q src main.py
```

### Dependency Validation

```powershell
python -m pip check
```

### Release Validation

The current release candidate has successfully completed executable generation, animation asset verification, installer compilation, and save file privacy scanning.

Final installation, upgrade, uninstall, and clean-machine compatibility testing should be completed before general release.

---

## Engineering Challenges

### Coordinating Independent Character Systems

Multiple subsystems can request control of the same character.

Interaction guards, explicit state transitions, cooldowns, and state restoration were introduced to reduce conflicts between movement, animations, dialogue, furniture interactions, and couple activities.

### Managing Persistent Game State

The application evolved from basic JSON persistence toward structured SQLite storage with migration, backup, validation, and automatic saving mechanisms.

Separating persistent game state from temporary runtime behavior helps maintain consistency across application restarts.

### Optimizing Continuous Desktop Rendering

Desktop pets may remain active for extended periods.

Animation caching, controlled playback, hidden-window behavior, resource cleanup, and periodic resource monitoring were implemented to reduce unnecessary processing and memory usage.

### Supporting Windows Application Distribution

Packaging a Python desktop application requires collecting its runtime, GUI libraries, image format plugins, animation resources, and application metadata.

A dedicated PowerShell build pipeline and Inno Setup configuration were developed to automate executable generation, resource validation, privacy checks, and installer compilation.

### Protecting Player Data

Application resources and persistent player data are stored separately.

Release packaging is restricted to application binaries and required resources to avoid unintentionally distributing developer save files.

---

## Development Roadmap

### Completed

- [x] Desktop pet foundation
- [x] Character physics and movement
- [x] GIF animation rendering
- [x] Character behavior system
- [x] Dialogue bubble system
- [x] Virtual pet care
- [x] Food and inventory management
- [x] Virtual currency system
- [x] Relationship simulation
- [x] Furniture and home system
- [x] Character progression
- [x] Achievement system
- [x] SQLite persistence
- [x] Save migration and backups
- [x] Windows system tray integration
- [x] Windows startup integration
- [x] Environment awareness
- [x] Chinese localization
- [x] Personalized character preferences
- [x] Study companion system
- [x] Dedicated couple animation system
- [x] Performance optimization
- [x] Runtime stability benchmark
- [x] Standalone executable generation
- [x] Release resource validation
- [x] Save file privacy scanning
- [x] Chinese-language Windows installer

### Release Tasks

- [ ] Final installation acceptance testing
- [ ] Upgrade and uninstall validation
- [ ] Clean-machine compatibility testing
- [ ] Third-party asset and dependency license review
- [ ] Public release publication

### Potential Future Improvements

- Additional character animations.
- Expanded furniture collections.
- More contextual character interactions.
- Improved interaction scheduling.
- Extended automated testing.
- Longer-duration performance benchmarks.
- Additional accessibility options.
- Improved high-DPI display support.
- Optional application update mechanism.
- Cross-platform desktop compatibility.

---

## Project Goals

Bubuverse was developed to explore practical software engineering concepts through a complete desktop application lifecycle.

The project demonstrates experience with:

- Object-oriented programming.
- Modular software architecture.
- Event-driven application development.
- Runtime state management.
- Desktop GUI development.
- Database integration.
- Persistent data management.
- Resource lifecycle management.
- Performance profiling.
- Windows API integration.
- Build automation.
- Application packaging.
- Software distribution.
- Version control.
- Incremental feature development.

The project emphasizes building an application that can be developed, tested, packaged, installed, and maintained beyond the initial prototype stage.

---

## Known Limitations

- Windows is currently the primary supported platform.
- The application interface is primarily in Simplified Chinese.
- Runtime performance may vary depending on hardware and display configuration.
- Automatic study detection relies on local application and window information.
- Some interactions may be delayed when characters are occupied by other activities.
- The installer is currently unsigned and may trigger Windows SmartScreen warnings.
- Long-duration stability and clean-machine compatibility testing remain ongoing.

---

## Third-Party Assets and Dependencies

Bubuverse uses third-party animation assets and open-source software dependencies.

The original character artwork and animation assets remain the property of their respective rights holders.

The application source code and original engineering implementation are separate from third-party character artwork.

Public redistribution of bundled assets and dependencies is subject to their respective licenses and permissions.

---

## Author

Developed by **Wenbo Song**.

GitHub: [AlexSong97](https://github.com/AlexSong97)

---

## Acknowledgments

Bubuverse began as a personal gift and gradually evolved into a complete desktop software engineering project.

The project combines technical development with creativity, personalization, and everyday companionship.

Built with Python, Qt, and a lot of patience.
