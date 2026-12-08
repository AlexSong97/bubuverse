# Bubuverse

Bubuverse is a fully offline, single-player desktop pet
simulation game featuring two autonomous companion
characters, virtual pet care, relationship progression,
mini-games, collectibles, and personalized memories.

The application is designed for Windows and provides
a silent, distraction-free desktop companionship
experience without requiring an account, internet
connection, or external server.

## Features

### Desktop Pet System

- Transparent and frameless desktop windows
- Independent character rendering and movement
- Adjustable pet sizes
- Mouse-based dragging
- Always-on-top window controls
- Autonomous walking and idle behavior
- Gravity and falling simulation
- Desktop boundary detection
- Independent physics engines
- Dynamic speech bubbles

### Animation Engine

- Hybrid GIF and procedural animation rendering
- Fifteen animation states per character
- Direction-aware character rendering
- Automatic GIF asset validation
- Procedural fallback for missing assets
- Runtime animation asset reloading
- Visibility-aware animation pausing
- Time-based breathing and blinking animations

### Personality and Behavior

- Independent character personalities
- Dynamic hunger, mood, energy, and affection
- Autonomous behavior decision-making
- Interactive feeding and sleeping
- Click-based emotional responses
- Dynamic cleanliness and bathing
- Real-time pet statistics

### Relationship System

- Autonomous interactions between characters
- Target-based movement and proximity detection
- Hugging, kissing, chasing, and reconciliation
- Sleep companionship
- Shared affection progression
- Interruptible interaction state machine
- Persistent relationship statistics

### Desktop Environment Awareness

- Windows API integration using ctypes
- User inactivity detection
- Automatic sleeping and waking
- Fullscreen detection
- Automatic do-not-disturb behavior
- Battery monitoring
- Activity-based break reminders
- Time-based greetings
- System tray integration

### Pet Care and Virtual Economy

- Shared virtual currency
- Daily check-in rewards
- Food shop and inventory management
- Individual food preferences
- Single-pet and shared feeding
- Persistent care statistics
- Inventory consistency validation

### Home and Gardening

- Furniture shop
- Custom desktop furniture rendering
- Draggable furniture
- Persistent furniture placement
- Shared sleeping areas
- Strawberry planting and harvesting
- Offline plant growth
- Collectible achievements

### Mini-Games

- Strawberry catching
- Memory matching
- Reaction-based whack game
- Visual keyboard rhythm game
- Reusable game lifecycle architecture
- Collision detection
- Dynamic difficulty
- Unique game sessions
- Duplicate reward prevention
- Persistent high scores
- Shared economy integration

### Personalized Experiences

- Relationship duration tracking
- Anniversary countdowns
- Annual and one-time special dates
- Randomized love letter delivery
- Persistent letter inbox
- Private photo album
- Secret-code Easter eggs
- Personalized text messages
- Morning and evening greetings
- Completely silent gameplay

### Growth and Progression

- Experience points and character levels
- Daily quests
- Persistent quest progress
- Unlockable skills
- Seasonal events
- Holiday rewards
- Random life events
- Automated growth diary
- Offline travel progression
- Collectible souvenirs
- Weighted random rewards

### Settings Center

- Simplified Chinese settings interface
- Independent character size controls
- Always-on-top configuration
- Desktop environment configuration
- Fullscreen do-not-disturb configuration
- Real-time CPU and memory monitoring
- Animation asset inspection
- Runtime asset reloading
- Local save management
- Default settings restoration
- Persistent application settings

### Data Persistence

- SQLite-based local storage
- Repository-based data access
- Transactional database writes
- Rollback support
- Parameterized SQL queries
- Database schema versioning
- Automatic migration from legacy JSON saves
- Automatic saving
- Offline energy recovery
- Database integrity validation
- Periodic database backups
- Backup rotation
- Manual backup restoration

## Technology Stack

| Technology | Purpose |
| --- | --- |
| Python | Core application logic |
| PySide6 | Desktop GUI and event handling |
| QPainter | Procedural graphics and rendering |
| QMovie | GIF animation playback |
| SQLite | Local data persistence |
| psutil | System and process monitoring |
| ctypes | Native Windows API integration |
| Git | Version control |
| GitHub | Source code hosting |

## Architecture

Bubuverse uses a modular architecture that separates
application management, character behavior, physics,
rendering, persistence, and user interfaces.

The application uses Qt timers and an event-driven
execution model to coordinate independent gameplay
systems without requiring a remote backend.

## Getting Started

### Requirements

- Windows
- Python 3.10 or later
- pip

### Installation

Clone the repository:

```bash
git clone https://github.com/AlexSong97/bubuverse.git
cd bubuverse
```

Create a virtual environment:

```powershell
python -m venv .venv
```

Install dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run the application:

```powershell
.\.venv\Scripts\python.exe main.py
```

## Personalization

Bubuverse supports private letters, anniversary dates,
photos, and hidden surprises.

Personal configuration can be stored in:

```text
private/love.json
```

Personal photos can be stored in:

```text
private/photos/
```

The private directory is excluded from version control.

## Animation Assets

Character animations are organized by character and
animation state.

```text
assets/
    animations/
        bubu/
        dudu/
```

The animation engine automatically validates available
GIF files and uses procedural rendering when an asset
is unavailable.

Third-party assets remain subject to their respective
ownership and licensing terms.

## Local Storage

Game data is stored locally on Windows:

```text
%LOCALAPPDATA%\Bubuverse
```

The application uses SQLite for persistent game state,
settings, relationship statistics, inventory, and
progression data.

List available database backups:

```powershell
.\.venv\Scripts\python.exe main.py --list-backups
```

Restore a database backup:

```powershell
.\.venv\Scripts\python.exe main.py --restore BACKUP
```

## Privacy

- No user accounts
- No external servers
- No cloud synchronization
- No required internet connection
- No music or audio playback
- Personal content remains on the local device

## Roadmap

- Complete Simplified Chinese localization
- Windows startup integration
- Advanced movement configuration
- Persistent desktop positioning
- Independent pet visibility controls
- Low-power operation
- Animation performance optimization
- Windows executable packaging

## Project Status

Currently in active development.