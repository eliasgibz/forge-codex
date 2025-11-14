"""
Modal dialogs for Forge Codex.
"""

from textual.screen import ModalScreen
from textual.widgets import Static, Button, Select, Input, Label, RadioButton, RadioSet
from textual.containers import Container, Vertical, Horizontal, Grid
from textual.app import ComposeResult
from typing import List, Dict, Tuple


class NameGeneratorModal(ModalScreen):
    """Modal for generating entity names."""

    CSS = """
    NameGeneratorModal {
        align: center middle;
    }

    #name_gen_dialog {
        width: 70;
        height: auto;
        border: thick $primary;
        background: $surface;
        padding: 1 2;
    }

    .name_option {
        margin: 0 1;
    }

    .button-row {
        margin-top: 1;
        height: auto;
    }
    """

    def __init__(self, cultural_rules: List[Dict], entity_type: str = "character", **kwargs):
        super().__init__(**kwargs)
        self.cultural_rules = cultural_rules
        self.entity_type = entity_type
        self.generated_names = []
        self.selected_name = ""

    def compose(self) -> ComposeResult:
        """Compose the name generator modal."""
        with Container(id="name_gen_dialog"):
            yield Label("Generate Name", markup=True)
            yield Static("")  # Spacer

            # Cultural rule selector
            yield Label("Cultural Rule Set:")
            rule_options = [(rule['name'], rule['id']) for rule in self.cultural_rules]
            yield Select(options=rule_options, id="cultural_rule_select")

            # Entity type (if needed for different generation)
            yield Label("Entity Type:")
            yield Static(self.entity_type.capitalize())

            yield Static("")  # Spacer

            # Generated options container
            yield Label("Generated Options:")
            yield Vertical(id="name_options_container")

            yield Static("")  # Spacer

            # Selected name input (editable)
            yield Label("Selected Name:")
            yield Input(placeholder="Choose a name or edit", id="selected_name_input")

            # Buttons
            with Horizontal(classes="button-row"):
                yield Button("Generate", variant="primary", id="generate_button")
                yield Button("Use Selected", variant="success", id="use_button")
                yield Button("Cancel", id="cancel_button")

    def on_mount(self):
        """Auto-generate names when modal opens."""
        self.generate_names()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "generate_button":
            self.generate_names()
        elif event.button.id == "use_button":
            selected_input = self.query_one("#selected_name_input", Input)
            self.selected_name = selected_input.value
            if self.selected_name:
                self.dismiss(self.selected_name)
        elif event.button.id == "cancel_button":
            self.dismiss(None)

    def generate_names(self):
        """Generate name options."""
        from ..name_generation.generators import generate_multiple_character_names

        try:
            # Get selected cultural rule
            rule_select = self.query_one("#cultural_rule_select", Select)
            rule_id = rule_select.value

            # Find the rule
            rule = next((r for r in self.cultural_rules if r['id'] == rule_id), None)

            if not rule:
                return

            # Generate names
            self.generated_names = generate_multiple_character_names(rule, count=5)

            # Display options
            options_container = self.query_one("#name_options_container", Vertical)
            options_container.remove_children()

            for i, (name, method) in enumerate(self.generated_names):
                # Create clickable button for each name
                button = Button(
                    f"○ {name}  ({method})",
                    id=f"name_option_{i}",
                    classes="name_option"
                )
                options_container.mount(button)
        except Exception as e:
            # Handle error gracefully
            self.app.notify(f"Error generating names: {str(e)}", severity="error")

    def on_button_pressed_name_option(self, event: Button.Pressed):
        """Handle name option selection."""
        button_id = event.button.id
        if button_id and button_id.startswith("name_option_"):
            index = int(button_id.split("_")[-1])
            if 0 <= index < len(self.generated_names):
                name, _ = self.generated_names[index]

                # Update selected input
                selected_input = self.query_one("#selected_name_input", Input)
                selected_input.value = name

                # Update button labels to show selection
                for i, child in enumerate(self.query_one("#name_options_container").children):
                    if isinstance(child, Button):
                        child_index = int(child.id.split("_")[-1])
                        name_at_index, method = self.generated_names[child_index]
                        marker = "●" if child_index == index else "○"
                        child.label = f"{marker} {name_at_index}  ({method})"


class ConfirmDialog(ModalScreen):
    """Simple confirmation dialog."""

    CSS = """
    ConfirmDialog {
        align: center middle;
    }

    #confirm_dialog {
        width: 50;
        height: auto;
        border: thick $warning;
        background: $surface;
        padding: 1 2;
    }

    .button-row {
        margin-top: 1;
        height: auto;
    }
    """

    def __init__(self, message: str, **kwargs):
        super().__init__(**kwargs)
        self.message = message

    def compose(self) -> ComposeResult:
        """Compose the confirmation dialog."""
        with Container(id="confirm_dialog"):
            yield Static(self.message)
            yield Static("")  # Spacer

            with Horizontal(classes="button-row"):
                yield Button("Confirm", variant="error", id="confirm_button")
                yield Button("Cancel", id="cancel_button")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "confirm_button":
            self.dismiss(True)
        elif event.button.id == "cancel_button":
            self.dismiss(False)


class NewCharacterModal(ModalScreen):
    """Modal for creating a new character."""

    CSS = """
    NewCharacterModal {
        align: center middle;
    }

    #new_char_dialog {
        width: 60;
        height: auto;
        border: thick $primary;
        background: $surface;
        padding: 1 2;
    }

    .button-row {
        margin-top: 1;
        height: auto;
    }
    """

    def __init__(self, categories: List[Dict], cultural_rules: List[Dict], **kwargs):
        super().__init__(**kwargs)
        self.categories = categories
        self.cultural_rules = cultural_rules

    def compose(self) -> ComposeResult:
        """Compose the new character dialog."""
        with Container(id="new_char_dialog"):
            yield Label("Create New Character")
            yield Static("")  # Spacer

            yield Label("Name:")
            yield Input(placeholder="Character name", id="new_name")

            yield Label("Power Category:")
            cat_options = [("None", None)] + [(c['name'], c['id']) for c in self.categories]
            yield Select(options=cat_options, id="new_category")

            yield Label("Cultural Origin:")
            rule_options = [("None", None)] + [(r['name'], r['id']) for r in self.cultural_rules]
            yield Select(options=rule_options, id="new_cultural_origin")

            yield Label("Peak Level (1-7):")
            yield Input(value="1", id="new_peak")

            yield Label("Soul Core Level (1-10):")
            yield Input(value="1", id="new_core")

            with Horizontal(classes="button-row"):
                yield Button("Create", variant="success", id="create_button")
                yield Button("Generate Name", variant="primary", id="gen_name_button")
                yield Button("Cancel", id="cancel_button")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "create_button":
            # Gather form data
            data = {
                'name': self.query_one("#new_name", Input).value,
                'power_category_id': self.query_one("#new_category", Select).value,
                'cultural_origin_id': self.query_one("#new_cultural_origin", Select).value,
                'peak_level': int(self.query_one("#new_peak", Input).value or 1),
                'soul_core_level': int(self.query_one("#new_core", Input).value or 1),
                'status': 'draft',
                'known_boons': [],
                'has_runes': 0,
                'tags': '',
                'notes': ''
            }
            self.dismiss(data)

        elif event.button.id == "gen_name_button":
            # Open name generator
            self.app.push_screen(
                NameGeneratorModal(self.cultural_rules, "character"),
                self._handle_generated_name
            )

        elif event.button.id == "cancel_button":
            self.dismiss(None)

    def _handle_generated_name(self, name: str):
        """Handle name from generator."""
        if name:
            self.query_one("#new_name", Input).value = name


class UniversalEntityModal(ModalScreen):
    """Universal modal for creating different entity types."""

    CSS = """
    UniversalEntityModal {
        align: center middle;
    }

    #entity_dialog {
        width: 70;
        height: auto;
        max-height: 90%;
        border: thick $primary;
        background: $surface;
        padding: 1 2;
    }

    .button-row {
        margin-top: 1;
        height: auto;
    }
    """

    def __init__(self, entity_type: str, cultural_rules: List[Dict], locations: List[Dict] = None,
                 categories: List[Dict] = None, **kwargs):
        super().__init__(**kwargs)
        self.entity_type = entity_type
        self.cultural_rules = cultural_rules
        self.locations = locations or []
        self.categories = categories or []

    def compose(self) -> ComposeResult:
        """Compose the entity creation dialog."""
        with ScrollableContainer(id="entity_dialog"):
            yield Label(f"Create New {self.entity_type.capitalize()}")
            yield Static("")  # Spacer

            yield Label("Name:")
            yield Input(placeholder=f"{self.entity_type.capitalize()} name", id="entity_name")

            # Entity-specific fields
            if self.entity_type == "location":
                yield Label("Type:")
                yield Input(placeholder="e.g., City, Fortress, Region", id="location_type")

                yield Label("Region:")
                yield Input(placeholder="Region name", id="region")

                yield Label("Population:")
                yield Input(value="0", id="population", type="integer")

            elif self.entity_type == "material":
                yield Label("Type:")
                yield Input(placeholder="e.g., Metal, Stone, Crystal", id="material_type")

                yield Label("Rarity:")
                yield Select(
                    options=[
                        ("Common", "common"),
                        ("Uncommon", "uncommon"),
                        ("Rare", "rare"),
                        ("Legendary", "legendary"),
                        ("Unique", "unique")
                    ],
                    value="common",
                    id="rarity"
                )

            elif self.entity_type == "creature":
                yield Label("Type:")
                yield Input(placeholder="e.g., Beast, Undead, Elemental", id="creature_type")

                yield Label("Threat Level (1-10):")
                yield Input(value="1", id="threat_level", type="integer")

            elif self.entity_type == "faction":
                yield Label("Type:")
                yield Input(placeholder="e.g., Guild, Order, Clan", id="faction_type")

                yield Label("Member Count:")
                yield Input(value="0", id="member_count", type="integer")

            elif self.entity_type == "concept":
                yield Label("Type:")
                yield Input(placeholder="e.g., Magical Law, Prophecy", id="concept_type")

                if self.categories:
                    yield Label("Related Category:")
                    cat_options = [("None", None)] + [(c['name'], c['id']) for c in self.categories]
                    yield Select(options=cat_options, id="related_category")

            elif self.entity_type == "event":
                yield Label("Type:")
                yield Input(placeholder="e.g., Battle, Treaty, Discovery", id="event_type")

                yield Label("Date:")
                yield Input(placeholder="e.g., Year 1200, Age of Heroes", id="event_date")

            # Common fields
            yield Label("Cultural Origin:")
            rule_options = [("None", None)] + [(r['name'], r['id']) for r in self.cultural_rules]
            yield Select(options=rule_options, id="cultural_origin")

            yield Label("Description:")
            yield Input(placeholder="Brief description", id="description")

            yield Label("Tags (comma-separated):")
            yield Input(placeholder="tag1, tag2, tag3", id="tags")

            with Horizontal(classes="button-row"):
                yield Button("Create", variant="success", id="create_button")
                yield Button("Generate Name", variant="primary", id="gen_name_button")
                yield Button("Cancel", id="cancel_button")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "create_button":
            try:
                # Gather common data
                data = {
                    'name': self.query_one("#entity_name", Input).value,
                    'cultural_origin_id': self.query_one("#cultural_origin", Select).value,
                    'description': self.query_one("#description", Input).value or '',
                    'tags': self.query_one("#tags", Input).value or '',
                    'status': 'draft',
                    'notes': ''
                }

                # Add entity-specific fields
                if self.entity_type == "location":
                    data['location_type'] = self.query_one("#location_type", Input).value or ''
                    data['region'] = self.query_one("#region", Input).value or ''
                    data['population'] = int(self.query_one("#population", Input).value or 0)

                elif self.entity_type == "material":
                    data['material_type'] = self.query_one("#material_type", Input).value or ''
                    data['rarity'] = self.query_one("#rarity", Select).value
                    data['properties'] = ''
                    data['uses'] = ''

                elif self.entity_type == "creature":
                    data['creature_type'] = self.query_one("#creature_type", Input).value or ''
                    data['threat_level'] = int(self.query_one("#threat_level", Input).value or 1)
                    data['abilities'] = ''
                    data['weaknesses'] = ''

                elif self.entity_type == "faction":
                    data['faction_type'] = self.query_one("#faction_type", Input).value or ''
                    data['member_count'] = int(self.query_one("#member_count", Input).value or 0)
                    data['goals'] = ''
                    data['resources'] = ''

                elif self.entity_type == "concept":
                    data['concept_type'] = self.query_one("#concept_type", Input).value or ''
                    data['related_category_id'] = self.query_one("#related_category", Select).value if self.categories else None
                    data['manifestation'] = ''
                    data['rules'] = ''

                elif self.entity_type == "event":
                    data['event_type'] = self.query_one("#event_type", Input).value or ''
                    data['date'] = self.query_one("#event_date", Input).value or ''
                    data['participants'] = ''
                    data['outcome'] = ''

                self.dismiss(data)

            except Exception as e:
                self.app.notify(f"Error creating entity: {str(e)}", severity="error")

        elif event.button.id == "gen_name_button":
            # Open name generator
            self.app.push_screen(
                NameGeneratorModal(self.cultural_rules, self.entity_type),
                self._handle_generated_name
            )

        elif event.button.id == "cancel_button":
            self.dismiss(None)

    def _handle_generated_name(self, name: str):
        """Handle name from generator."""
        if name:
            self.query_one("#entity_name", Input).value = name


class ExportModal(ModalScreen):
    """Modal for exporting data."""

    CSS = """
    ExportModal {
        align: center middle;
    }

    #export_dialog {
        width: 60;
        height: auto;
        border: thick $primary;
        background: $surface;
        padding: 1 2;
    }

    .button-row {
        margin-top: 1;
        height: auto;
    }
    """

    def __init__(self, entity_type: str = None, entities: List[Dict] = None, **kwargs):
        super().__init__(**kwargs)
        self.entity_type = entity_type
        self.entities = entities or []

    def compose(self) -> ComposeResult:
        """Compose the export dialog."""
        with Container(id="export_dialog"):
            yield Label("Export Data")
            yield Static("")

            yield Label("Format:")
            yield Select(
                options=[
                    ("Markdown", "markdown"),
                    ("HTML", "html"),
                    ("JSON", "json")
                ],
                value="markdown",
                id="export_format"
            )

            yield Label("Scope:")
            yield Select(
                options=[
                    ("Current Selection", "selection"),
                    ("All Current Type", "type"),
                    ("All Data", "all")
                ],
                value="selection",
                id="export_scope"
            )

            yield Static("")

            with Horizontal(classes="button-row"):
                yield Button("Export", variant="success", id="export_button")
                yield Button("Cancel", id="cancel_button")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "export_button":
            format_type = self.query_one("#export_format", Select).value
            scope = self.query_one("#export_scope", Select).value
            self.dismiss((format_type, scope))
        elif event.button.id == "cancel_button":
            self.dismiss(None)


class HelpModal(ModalScreen):
    """Modal showing help documentation."""

    CSS = """
    HelpModal {
        align: center middle;
    }

    #help_dialog {
        width: 80;
        height: 80%;
        border: thick $primary;
        background: $surface;
        padding: 1 2;
    }

    .button-row {
        margin-top: 1;
        height: auto;
    }
    """

    def compose(self) -> ComposeResult:
        """Compose the help dialog."""
        with Container(id="help_dialog"):
            yield Label("Forge Codex - Help Documentation", markup=True)

            with ScrollableContainer():
                yield Static("""
[bold cyan]KEYBOARD SHORTCUTS:[/bold cyan]

[bold]Global:[/bold]
  Ctrl+Q  - Quit application
  F1      - Show this help
  F2      - Show settings

[bold]Entity Management:[/bold]
  Ctrl+N  - Create new entity
  Ctrl+E  - Edit selected entity
  Ctrl+S  - Save changes
  Ctrl+G  - Generate name
  Ctrl+X  - Export data

[bold]Views:[/bold]
  Ctrl+T  - Show timeline
  Ctrl+R  - Show relationships
  Ctrl+H  - Show version history

[bold]Navigation:[/bold]
  Tab     - Switch between panels
  Arrows  - Navigate lists
  Enter   - Select item

[bold cyan]ENTITY TYPES:[/bold cyan]

[bold]Characters[/bold] - Track characters with power systems
[bold]Locations[/bold] - Cities, regions, and places
[bold]Materials[/bold] - Unique materials and resources
[bold]Creatures[/bold] - Monsters and beings
[bold]Factions[/bold] - Organizations and groups
[bold]Concepts[/bold] - Abstract ideas and rules
[bold]Events[/bold] - Historical events and timeline entries

[bold cyan]POWER SYSTEM:[/bold cyan]

Categories: Greek god templates (Boundary, Order, Truth, Navigator)
Peak Levels: 1-7 (determines available boons)
Soul Core: 1-10 (magnitude of power)
Boons: Specific abilities within each category

[bold cyan]NAME GENERATION:[/bold cyan]

Uses Markov chains and linguistic rules based on real languages:
- Northern Giants: Swahili/Amharic blend (strong, guttural)
- Southern Artisans: Yoruba/Tamil blend (flowing, soft)
- Void-touched: Basque-inspired (alien, harsh)

You can create custom cultural rule sets for unique naming styles.

[bold cyan]EXPORT FORMATS:[/bold cyan]

- Markdown: For documentation and wikis
- HTML: For web viewing
- JSON: For data interchange and backups
                """, markup=True)

            with Horizontal(classes="button-row"):
                yield Button("Close", variant="primary", id="close_button")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if event.button.id == "close_button":
            self.dismiss(None)
