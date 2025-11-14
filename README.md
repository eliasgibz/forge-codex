# Forge Codex

A powerful TUI (Terminal User Interface) worldbuilding catalog tool for the "Box Giant" fantasy writing project.

## Features

### Phase 1 (Current Implementation)

- **Character Management**: Create, edit, and organize characters with detailed power system tracking
- **Power System**: Track the Boon system with Greek god templates (Boundary, Order, Truth, Navigator)
- **Name Generation**: Generate culturally-consistent names using linguistic rules inspired by African languages
- **Cultural Systems**: Three pre-populated cultural rule sets (Northern Giants, Southern Artisans, Void-touched)
- **Search & Filter**: Full-text search and status-based filtering
- **Keyboard-Driven Interface**: Efficient keyboard shortcuts for rapid data entry

### Entity Types (Phase 1)

1. **Characters** - Full CRUD with power system integration
2. **Categories** - Greek god conceptual templates for powers
3. **Boons** - Specific abilities within categories
4. **Cultural Rules** - Linguistic rule sets for name generation

## Installation

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd forge-codex
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Running the Application

```bash
python -m forge_codex
```

Or from the project root:
```bash
python forge_codex/main.py
```

### First Run

On first run, the application will automatically:
- Create the SQLite database
- Initialize tables
- Pre-populate Categories (4 Greek god templates)
- Pre-populate Boundary category Boons (7 abilities)
- Pre-populate Cultural Rule sets (3 cultures)

The database file will be created at: `forge_codex/data/forge_codex.db`

### Keyboard Shortcuts

**Global:**
- `Ctrl+Q` - Quit application
- `?` - Show help

**Entity Management:**
- `Ctrl+N` - Create new entity
- `Ctrl+E` - Edit selected entity
- `Ctrl+S` - Save changes
- `Ctrl+D` - Delete selected entity

**Tools:**
- `Ctrl+G` - Generate name

**Navigation:**
- `Tab` - Switch between panels
- `Arrow Keys` - Navigate lists
- `Enter` - Select item

## Database Schema

### Characters
- Personal info (name, cultural origin)
- Power system (category, peak level, soul core, known boons)
- Status tracking (draft/in-progress/complete)
- Tags and notes

### Categories
- Name (e.g., "Boundary")
- Theme (core concept)
- God template (Greek god association)
- Spectrum description

### Boons
- Name
- Category association
- Peak required (1-7)
- Spectrum position (early/mid/late)
- Description and effects

### Cultural Rules
- Linguistic parameters (phonetic inventory, syllable structure)
- Modification techniques (sound shifts, vowel drift, gemination)
- Naming conventions per entity type
- Example names for Markov training

## Name Generation System

The name generator uses a hybrid approach:

1. **Markov Chain Generation** - Trains on example names to create natural-sounding variants
2. **Template-Based Generation** - Uses syllable structure patterns (CV, CVC, CVCV)
3. **Modification Pipeline** - Applies sound shifts, vowel drift, and gemination

### Cultural Rule Sets

**Northern Giants** (Swahili/Amharic blend)
- Guttural, strong sounds
- Themes: metal, forge, stone, strength
- Example: Shimbok, Kragmar, Thulkor

**Southern Artisans** (Yoruba/Tamil blend)
- Flowing, soft sounds
- Themes: craft, wisdom, flow, art
- Example: Ayọri, Miralis, Lenara

**Void-touched** (Basque-inspired)
- Alien, harsh sounds
- Themes: void, corruption, chaos
- Example: Khatzei, Txeka, Akhei

## Power System

### Categories (Greek God Templates)

1. **Boundary (Hermes)** - Thresholds, borders, transitions
2. **Order (Zeus)** - Law, hierarchy, structure
3. **Truth (Apollo)** - Revelation, light, prophecy
4. **Navigator (Poseidon)** - Sea, emotions, dreams, mind

### Peak Levels (1-7)

Each peak unlocks a new boon. Characters progress through peaks as they grow in power.

### Soul Core (1-10)

Determines the magnitude of power - how strong each ability manifests.

### Boons

Specific abilities within each category. Example Boundary boons:
1. Enhancement - Strengthen physical boundaries
2. Barriers - Create protective boundaries
3. Phasing - Pass through boundaries
4. Teleportation - Cross boundaries instantly
5. Illusions - Manipulate perceived boundaries
6. Puppeteering - Control boundaries of self/other
7. Conceptual Manipulation - Reality-level boundary control

## Project Structure

```
forge_codex/
├── main.py               # Entry point
├── database/
│   ├── schema.py         # Database schema and initialization
│   └── models.py         # CRUD operations
├── ui/
│   ├── app.py            # Main Textual application
│   ├── panels.py         # Left/right panel components
│   ├── modals.py         # Modal dialogs
│   └── widgets.py        # Custom widgets
├── name_generation/
│   ├── markov.py         # Markov chain implementation
│   ├── template.py       # Template-based generation
│   ├── modifications.py  # Sound shifts and modifications
│   └── generators.py     # Entity-specific generators
└── data/
    └── forge_codex.db    # SQLite database (auto-created)
```

## Development

### Testing Database Initialization

```bash
python forge_codex/database/schema.py
```

This will create/reset the database and populate it with default data.

### Adding New Entities

To add support for new entity types (Locations, Materials, Creatures, etc.):

1. Add table definition in `database/schema.py`
2. Add model class in `database/models.py`
3. Add UI panel/form in `ui/panels.py`
4. Update `ui/app.py` to handle the new entity type

## Phase 2 Roadmap

Planned features for the next phase:

- **More Entity Types**: Locations, Materials, Creatures, Factions, Concepts, Events
- **Relationship System**: Link entities together (member_of, ally/enemy, etc.)
- **Timeline View**: Chronological event tracking
- **Version History**: Track changes with snapshots and restore capability
- **Advanced Filters**: Complex filtering by tags, date ranges, etc.
- **Cultural Rules Editor**: UI for creating/editing linguistic rule sets

## Phase 3 Roadmap

- **Export Functionality**: Markdown, HTML, JSON export
- **Settings Page**: Customize appearance and behavior
- **Dashboard**: Statistics and recent items overview
- **Improved Styling**: Better themes and visual polish

## Troubleshooting

### Database Errors

If you encounter database errors, try resetting the database:
```bash
rm forge_codex/data/forge_codex.db
python -m forge_codex
```

### Import Errors

Ensure you're in the project root directory and have activated your virtual environment:
```bash
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Display Issues

Make sure your terminal supports Unicode and has a reasonable size (minimum 80x24).

## Contributing

This is a personal worldbuilding tool for the Box Giant project. Phase 1 focuses on core functionality for character and power system management.

## License

Private project - All rights reserved.

## Credits

- TUI Framework: [Textual](https://github.com/Textualize/textual)
- Name Generation: Custom implementation with linguistic rule-based system
- Inspired by: Real-world languages (Swahili, Amharic, Yoruba, Tamil, Basque) and Greek mythology

## Support

For issues or questions about using Forge Codex, please refer to this README or the in-app help (press `?`).