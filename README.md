# Bubuverse

Bubuverse is a fully offline, single-player desktop
pet simulation game featuring autonomous characters,
virtual pet care, mini-games, relationship progression,
collectibles, and personalized experiences.

All game data is stored locally. No account,
internet connection, or external server is required.
## Current Features

- Transparent and frameless desktop window
- Always-on-top rendering
- Mouse-based dragging
- GIF animation support
- Built-in placeholder character
- Right-click exit menu
- Autonomous movement with randomized walking and idle states
- Time-based gravity and falling simulation
- Desktop boundary detection and automatic direction changes
- Independent physics engine for each pet
- Drag-aware movement control
- Pause and resume movement controls
- Individual personality configurations
- Dynamic hunger, mood, energy, and affection attributes
- Autonomous behavior decision system
- Interactive feeding and sleeping mechanics
- Click-based emotional responses
- Dynamic speech bubbles
- Real-time pet statistics
- Autonomous interactions between desktop pets
- Target-based movement and proximity detection
- Weighted random interaction selection
- Hugging, kissing, chasing, and reconciliation events
- Sleep companionship behavior
- Shared relationship and affection progression
- Interruptible interaction state machine
- Relationship statistics and progression levels
- Windows desktop environment awareness
- Native Windows API integration using ctypes
- User inactivity detection
- Automatic sleep and wake-up behavior
- Time-based greetings and late-night reminders
- Battery monitoring and low-power notifications
- Activity-based break reminders
- Fullscreen detection and automatic do-not-disturb mode
- Cursor proximity detection
- System tray integration and application controls
- Virtual currency and daily check-in rewards
- Food shop with inventory management
- Individual food preferences and attribute bonuses
- Single-pet and shared feeding interactions
- Dynamic cleanliness and bathing mechanics
- Interactive pet care dashboard
- Local JSON-based save system
- Atomic file replacement for safer data persistence
- Automatic saving and persistent care statistics
- Input validation and inventory consistency checks
- Furniture shop with shared virtual currency
- Custom desktop furniture rendering using QPainter
- Draggable furniture with persistent placement
- Shared bed and sleeping interactions
- Strawberry planting, watering, and harvesting
- Offline plant growth based on real-world timestamps
- Collectible achievements and permanent unlocks
- Tab-based home management interface
- Shared inventory and economy integration
- Fullscreen-aware furniture visibility
- Integrated mini-game arcade with four playable games
- Strawberry catching game with collision detection
- Memory matching game with randomized card layouts
- Reaction-based whack game with dynamic difficulty
- Keyboard-based rhythm timing game
- Reusable game lifecycle and timing architecture
- Unique game sessions and duplicate reward prevention
- Shared virtual currency and game reward integration
- Persistent high scores and gameplay statistics
- Real-time game rendering using PySide6 and QPainter
- Mouse and keyboard input handling
- Personalized relationship and anniversary tracking
- Annual and one-time special date reminders
- Randomized love letter delivery system
- Persistent letter inbox with duplicate prevention
- Private photo album and memory descriptions
- Local voice message playback using Qt Multimedia
- Time-based morning and evening greetings
- Secret-code Easter eggs with one-time rewards
- Configuration-driven personalized content
- Private media isolation from the public repository
- Validated local media paths
- SQLite-based local game state persistence
- Automatic migration from legacy JSON saves
- Transactional database writes and rollback support
- Repository-based data access architecture
- Parameterized SQL queries
- Database schema versioning
- Persistent pet statistics and relationship progression
- Offline energy recovery
- Periodic automatic database backups
- Backup rotation and manual restoration
- Database integrity validation
- Single-instance application protection
- System tray data management tools
- Long-term pet progression and experience system
- Level-based skill and travel unlocking
- Randomly generated daily quests
- Persistent quest progress and reward tracking
- Seasonal and holiday events
- Local time-based day and night tracking
- Random pet life events
- Automated pet diary
- Offline-compatible travel progression
- Weighted random souvenir rewards
- Multiple collectible rarity tiers
- Integrated growth management dashboard
- Fully offline single-player gameplay
- Hybrid GIF and procedural animation engine
- Real-time character rendering with QPainter
- Time-based breathing and blinking animations
- Direction-aware character rendering
- Animated walking, sleeping, eating and dragging
- Dynamic emotional and relationship effects
- Automatic animation asset validation
- Cached GIF frame decoding
- Procedural fallback for missing animation assets
- Runtime animation asset reloading
- Visibility-aware animation pausing
## Technology Stack

- Python
- PySide6
- Git and GitHub
- psutil
- Windows API (Win32)
- ctypes
- SQLite
- Python sqlite3
- SQL

## Getting Started

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the application:

```bash
python main.py
```

## Roadmap

- Autonomous movement
- Animation management
- Dual-character interactions
- Emotion and personality systems
- Desktop environment awareness
- Pet life simulation
- Mini-games and collectibles
- Personalized memories and anniversary events
- Real-time companion synchronization
- Windows application packaging

## Assets

Third-party character assets and personal content are not included in this repository.

## Project Status

Currently in active development.

## Personalization

Bubuverse supports personalized letters, anniversary dates,
photos, voice messages, and hidden surprises.

Copy `docs/love.example.json` to `private/love.json`
and customize the configuration.

Place personal photos in `private/photos/` and voice
recordings in `private/voices/`.

The private directory is excluded from version control
to keep personal content separate from the public project.

## Data Persistence

Bubuverse uses SQLite to persist game state locally.

Existing JSON saves are automatically migrated during
the first database initialization.

The original JSON save is preserved for compatibility.

The persistence layer supports transactional writes,
database integrity checks, automatic backups, and
manual backup restoration.

On Windows, game data is stored in:

%LOCALAPPDATA%\Bubuverse

Personal configuration and local game data are not
included in the public repository.