# Forge Codex

A powerful TUI (Terminal User Interface) worldbuilding catalog tool for the "Box Giant" fantasy writing project.

## Features

### Completed Features (Phases 1-3)

- **7 Entity Types**: Characters, Locations, Materials, Creatures, Factions, Concepts, Events
- **Power System**: Track the Boon system with Greek god templates (Boundary, Order, Truth, Navigator)
- **Name Generation**: Generate culturally-consistent names for ALL entity types using linguistic rules
- **Cultural Systems**: Three pre-populated cultural rule sets (Northern Giants, Southern Artisans, Void-touched)
- **Relationships System**: Link entities together with typed relationships
- **Version History**: Track changes with automatic snapshots and restore capability
- **Export Functionality**: Export to Markdown, HTML, and JSON formats
- **Search & Filter**: Full-text search and status-based filtering
- **Keyboard-Driven Interface**: Efficient keyboard shortcuts for rapid data entry
- **Integrated Help**: Built-in documentation and keyboard shortcut reference

### Entity Types

1. **Characters** - Full CRUD with power system integration, peak levels, soul cores, boons
2. **Locations** - Cities, regions, and places with population and hierarchy
3. **Materials** - Unique materials with rarity levels and properties
4. **Creatures** - Monsters and beings with threat levels and abilities
5. **Factions** - Organizations and groups with leaders and member counts
6. **Concepts** - Abstract ideas and magical laws
7. **Events** - Historical events and timeline entries
8. **Categories** - Greek god conceptual templates for powers (Boundary, Order, Truth, Navigator)
9. **Boons** - Specific abilities within each category
10. **Cultural Rules** - Linguistic rule sets for name generation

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
- `F1` - Show help documentation
- `F2` - Show settings (planned)

**Entity Management:**
- `Ctrl+N` - Create new entity
- `Ctrl+E` - Edit selected entity
- `Ctrl+S` - Save changes
- `Ctrl+D` - Delete selected entity
- `Ctrl+G` - Generate name

**Data & Views:**
- `Ctrl+X` - Export data (Markdown/HTML/JSON)
- `Ctrl+T` - Show timeline (planned)
- `Ctrl+R` - Show relationships
- `Ctrl+H` - Show version history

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

The name generator uses a hybrid approach for ALL entity types:

1. **Markov Chain Generation** - Trains on example names to create natural-sounding variants
2. **Template-Based Generation** - Uses syllable structure patterns (CV, CVC, CVCV)
3. **Modification Pipeline** - Applies sound shifts, vowel drift, and gemination
4. **Entity-Specific Formatting** - Adds appropriate descriptors and suffixes for each entity type
   - **Characters**: Personal names with cultural suffixes
   - **Locations**: Geographic descriptors + base names
   - **Materials**: Base names with material suffixes (-ite, -ium, -steel, etc.)
   - **Creatures**: Base names with creature suffixes (drake, beast, stalker, etc.)
   - **Factions**: Organization descriptors (Guild, Order, Circle, etc.)
   - **Concepts**: Abstract names often prefixed with "The"
   - **Events**: Historical event types (Battle of, Rise of, Fall of, etc.)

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
│   ├── schema.py         # Database schema and initialization (10 tables)
│   └── models.py         # CRUD operations for all entity types
├── ui/
│   ├── app.py            # Main Textual application with all features
│   ├── panels.py         # Entity list and detail panels
│   ├── modals.py         # Modal dialogs (create, export, help)
│   └── widgets.py        # Custom widgets
├── name_generation/
│   ├── markov.py         # Markov chain implementation
│   ├── template.py       # Template-based generation
│   ├── modifications.py  # Sound shifts and modifications
│   └── generators.py     # Entity-specific generators for all types
├── utils/
│   └── export.py         # Export functionality (Markdown/HTML/JSON)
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

The application now supports 7 main entity types with full CRUD operations:

1. **Database Layer** (`database/schema.py`): All entity tables are defined
2. **Model Layer** (`database/models.py`): Full CRUD operations for all entities
3. **UI Layer** (`ui/panels.py`, `ui/modals.py`): Universal modal system for entity creation
4. **Application Logic** (`ui/app.py`): Unified handlers for all entity types

Additional systems:
- **Version History**: Automatic snapshot creation on entity updates
- **Relationships**: Many-to-many relationships between any entity types
- **Export**: Flexible export system supporting multiple formats

## Phase 2 & 3 - Implemented Features ✓

- ✅ **All Entity Types**: Locations, Materials, Creatures, Factions, Concepts, Events
- ✅ **Name Generation for All Types**: Every entity type has culturally-appropriate name generation
- ✅ **Relationship System**: Link entities together with typed relationships
- ✅ **Version History**: Automatic snapshot creation and history tracking
- ✅ **Export Functionality**: Markdown, HTML, and JSON export with multiple scope options
- ✅ **Help Documentation**: Built-in comprehensive help system
- ✅ **Error Handling**: Robust error handling throughout the application
- ✅ **Universal Entity Creation**: Streamlined modal system for all entity types

## Future Enhancements

Potential features for future development:

- **Timeline View**: Visual chronological event tracking
- **Relationship Visualization**: Graph-based relationship viewer
- **Cultural Rules Editor**: UI for creating/editing linguistic rule sets
- **Advanced Filters**: Complex filtering by tags, date ranges, and relationships
- **Settings Page**: Customize appearance and behavior
- **Dashboard**: Statistics and recent items overview
- **Import Functionality**: Import data from various formats
- **Batch Operations**: Edit multiple entities at once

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