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
        from textual.containers import ScrollableContainer

        with ScrollableContainer(id="name_gen_dialog"):
            yield Label("Generate Name", markup=True)
            yield Static("")  # Spacer

            # Cultural rule selector
            yield Label("Cultural Rule Set:")
            rule_options = [(rule['name'], rule['id']) for rule in self.cultural_rules]
            yield Select(options=rule_options, id="cultural_rule_select")

            # Entity type selector (allow users to change it)
            yield Label("Entity Type:")
            entity_type_options = [
                ("Characters", "characters"),
                ("Locations", "locations"),
                ("Materials", "materials"),
                ("Creatures", "creatures"),
                ("Factions", "factions"),
                ("Concepts", "concepts"),
                ("Events", "events"),
            ]
            yield Select(options=entity_type_options, value=self.entity_type, id="entity_type_select")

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

    def on_select_changed(self, event: Select.Changed) -> None:
        """Handle entity type selector changes."""
        if event.select.id == "entity_type_select":
            self.entity_type = event.value
            # Auto-regenerate names when entity type changes
            self.generate_names()

    def generate_names(self):
        """Generate name options."""
        from ..name_generation.generators import generate_multiple_names_for_entity

        try:
            # Get selected cultural rule
            rule_select = self.query_one("#cultural_rule_select", Select)
            rule_id = rule_select.value

            # Get selected entity type
            entity_type_select = self.query_one("#entity_type_select", Select)
            self.entity_type = entity_type_select.value

            # Find the rule
            rule = next((r for r in self.cultural_rules if r['id'] == rule_id), None)

            if not rule:
                return

            # Convert plural to singular for the name generator
            entity_type_singular = self.entity_type.rstrip('s') if self.entity_type.endswith('s') else self.entity_type

            # Generate names using the appropriate generator for the entity type
            self.generated_names = generate_multiple_names_for_entity(rule, entity_type_singular, count=5)

            # Display options - completely clear and rebuild to avoid duplicate ID errors
            options_container = self.query_one("#name_options_container", Vertical)

            # Remove all children to prevent duplicate ID errors
            for child in list(options_container.children):
                child.remove()

            # Mount new buttons with unique IDs based on timestamp to avoid conflicts
            import time
            timestamp = int(time.time() * 1000000)  # Microseconds for uniqueness

            for i, (name, method) in enumerate(self.generated_names):
                # Create clickable button for each name with timestamp-based unique ID
                button = Button(
                    f"○ {name}  ({method})",
                    id=f"name_option_{timestamp}_{i}",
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
            # Extract index from timestamp-based ID (format: name_option_TIMESTAMP_INDEX)
            parts = button_id.split("_")
            if len(parts) >= 3:
                try:
                    index = int(parts[-1])
                    if 0 <= index < len(self.generated_names):
                        name, _ = self.generated_names[index]

                        # Update selected input
                        selected_input = self.query_one("#selected_name_input", Input)
                        selected_input.value = name

                        # Update button labels to show selection
                        for i, child in enumerate(self.query_one("#name_options_container").children):
                            if isinstance(child, Button) and child.id.startswith("name_option_"):
                                # Extract index from this child's ID
                                child_parts = child.id.split("_")
                                if len(child_parts) >= 3:
                                    child_index = int(child_parts[-1])
                                    if 0 <= child_index < len(self.generated_names):
                                        name_at_index, method = self.generated_names[child_index]
                                        marker = "●" if child_index == index else "○"
                                        child.label = f"{marker} {name_at_index}  ({method})"
                except (ValueError, IndexError):
                    pass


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
                NameGeneratorModal(self.cultural_rules, "characters"),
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


class CulturalRulesManagerModal(ModalScreen):
    """Modal for managing cultural rule sets."""

    CSS = """
    CulturalRulesManagerModal {
        align: center middle;
    }

    #cultural_rules_dialog {
        width: 90;
        height: 90%;
        border: thick $primary;
        background: $surface;
        padding: 1 2;
    }

    .button-row {
        margin-top: 1;
        height: auto;
    }

    .form-section {
        margin-top: 1;
        margin-bottom: 1;
        border: solid $primary-background;
        padding: 1;
    }
    """

    def __init__(self, db_models, **kwargs):
        super().__init__(**kwargs)
        self.db_models = db_models
        self.cultural_rules = []
        self.selected_rule = None
        self.editing_mode = False

    def compose(self) -> ComposeResult:
        """Compose the cultural rules manager."""
        with ScrollableContainer(id="cultural_rules_dialog"):
            yield Label("Cultural Rules Manager", markup=True)
            yield Static("")  # Spacer

            # List of cultural rules
            yield Label("Existing Cultural Rules:")
            yield ListView(id="cultural_rules_list")

            # Management buttons
            with Horizontal(classes="button-row"):
                yield Button("New", variant="primary", id="new_rule_button")
                yield Button("Edit", id="edit_rule_button")
                yield Button("Duplicate", id="duplicate_rule_button")
                yield Button("Delete", variant="error", id="delete_rule_button")

            yield Static("")  # Spacer

            # Editor form (shown when creating/editing)
            yield Container(id="editor_container")

            # Bottom buttons
            with Horizontal(classes="button-row"):
                yield Button("Close", variant="primary", id="close_button")

    def on_mount(self):
        """Load cultural rules when modal opens."""
        self.refresh_rules_list()

    def refresh_rules_list(self):
        """Refresh the list of cultural rules."""
        try:
            self.cultural_rules = self.db_models.cultural_rules.get_all(active_only=False)
            rules_list = self.query_one("#cultural_rules_list", ListView)
            rules_list.clear()

            for rule in self.cultural_rules:
                active_marker = "●" if rule.get('is_active', 1) else "○"
                item = ListItem(Label(f"{active_marker} {rule['name']}"))
                item.rule_id = rule['id']
                rules_list.append(item)

        except Exception as e:
            self.app.notify(f"Error loading cultural rules: {str(e)}", severity="error")

    def on_list_view_selected(self, event) -> None:
        """Handle rule selection."""
        if event.list_view.id == "cultural_rules_list":
            selected_item = event.item
            if hasattr(selected_item, 'rule_id'):
                rule_id = selected_item.rule_id
                self.selected_rule = next((r for r in self.cultural_rules if r['id'] == rule_id), None)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        button_id = event.button.id

        if button_id == "new_rule_button":
            self.create_new_rule()
        elif button_id == "edit_rule_button":
            if self.selected_rule:
                self.edit_rule(self.selected_rule)
            else:
                self.app.notify("Please select a rule to edit", severity="warning")
        elif button_id == "duplicate_rule_button":
            if self.selected_rule:
                self.duplicate_rule(self.selected_rule)
            else:
                self.app.notify("Please select a rule to duplicate", severity="warning")
        elif button_id == "delete_rule_button":
            if self.selected_rule:
                self.push_screen(
                    ConfirmDialog(f"Delete cultural rule '{self.selected_rule['name']}'?"),
                    self._handle_delete_confirm
                )
            else:
                self.app.notify("Please select a rule to delete", severity="warning")
        elif button_id == "save_rule_button":
            self.save_current_rule()
        elif button_id == "cancel_edit_button":
            self.hide_editor()
        elif button_id == "close_button":
            self.dismiss(True)  # Signal that rules may have been updated

    def create_new_rule(self):
        """Create a new cultural rule."""
        new_rule = {
            'id': None,
            'name': '',
            'source_languages': [],
            'themes': [],
            'example_names': [],
            'phonetic_inventory': {
                'consonants': ['b', 'c', 'd', 'f', 'g', 'h', 'j', 'k', 'l', 'm', 'n', 'p', 'r', 's', 't', 'v', 'w', 'z'],
                'vowels': ['a', 'e', 'i', 'o', 'u']
            },
            'syllable_structure': 'CVC',
            'modification_techniques': {
                'gemination': True,
                'metathesis': False,
                'lenition': False
            },
            'naming_conventions': {
                'character': {'syllables': '2-3', 'suffix': ''}
            },
            'is_active': 1
        }
        self.show_editor(new_rule, is_new=True)

    def edit_rule(self, rule: Dict):
        """Edit an existing rule."""
        self.show_editor(rule, is_new=False)

    def duplicate_rule(self, rule: Dict):
        """Duplicate an existing rule."""
        duplicated = rule.copy()
        duplicated['id'] = None
        duplicated['name'] = f"{rule['name']} (Copy)"
        self.show_editor(duplicated, is_new=True)

    def show_editor(self, rule: Dict, is_new: bool):
        """Show the editor form."""
        self.editing_mode = True
        self.selected_rule = rule

        editor_container = self.query_one("#editor_container", Container)
        editor_container.remove_children()

        # Build editor form
        form = Vertical(id="editor_form")

        form.mount(Label("Edit Cultural Rule:" if not is_new else "New Cultural Rule:", style="bold cyan"))
        form.mount(Static(""))

        # Basic info
        form.mount(Label("Name:"))
        form.mount(Input(value=rule.get('name', ''), id="rule_name"))

        form.mount(Label("Source Languages (comma-separated):"))
        languages = ', '.join(rule.get('source_languages', []))
        form.mount(Input(value=languages, placeholder="e.g., Swahili, Amharic", id="rule_languages"))

        form.mount(Label("Themes (comma-separated):"))
        themes = ', '.join(rule.get('themes', []))
        form.mount(Input(value=themes, placeholder="e.g., Iron, Stone, Fire", id="rule_themes"))

        form.mount(Label("Example Names (comma-separated):"))
        examples = ', '.join(rule.get('example_names', []))
        form.mount(Input(value=examples, placeholder="e.g., Jabari, Kenzo, Amara", id="rule_examples"))

        # Phonetic inventory
        form.mount(Label("Consonants (comma-separated):"))
        phonetic_inv = rule.get('phonetic_inventory', {})
        consonants = ', '.join(phonetic_inv.get('consonants', []))
        form.mount(Input(value=consonants, id="rule_consonants"))

        form.mount(Label("Vowels (comma-separated):"))
        vowels = ', '.join(phonetic_inv.get('vowels', []))
        form.mount(Input(value=vowels, id="rule_vowels"))

        form.mount(Label("Syllable Structure:"))
        form.mount(Input(value=rule.get('syllable_structure', 'CVC'), placeholder="e.g., CVC, CVCV", id="rule_syllable"))

        # Active status
        form.mount(Label("Active:"))
        form.mount(Select(
            options=[("Yes", 1), ("No", 0)],
            value=rule.get('is_active', 1),
            id="rule_active"
        ))

        # Save buttons
        with Horizontal(classes="button-row"):
            form.mount(Button("Save", variant="success", id="save_rule_button"))
            form.mount(Button("Cancel", id="cancel_edit_button"))

        editor_container.mount(form)

    def hide_editor(self):
        """Hide the editor form."""
        self.editing_mode = False
        editor_container = self.query_one("#editor_container", Container)
        editor_container.remove_children()

    def save_current_rule(self):
        """Save the currently edited rule."""
        try:
            import json

            # Gather form data
            name = self.query_one("#rule_name", Input).value
            if not name:
                self.app.notify("Name is required", severity="error")
                return

            languages = [lang.strip() for lang in self.query_one("#rule_languages", Input).value.split(',') if lang.strip()]
            themes = [theme.strip() for theme in self.query_one("#rule_themes", Input).value.split(',') if theme.strip()]
            examples = [ex.strip() for ex in self.query_one("#rule_examples", Input).value.split(',') if ex.strip()]
            consonants = [c.strip() for c in self.query_one("#rule_consonants", Input).value.split(',') if c.strip()]
            vowels = [v.strip() for v in self.query_one("#rule_vowels", Input).value.split(',') if v.strip()]
            syllable_structure = self.query_one("#rule_syllable", Input).value or 'CVC'
            is_active = self.query_one("#rule_active", Select).value

            # Build cultural rule data
            rule_data = {
                'name': name,
                'source_languages': json.dumps(languages),
                'blend_ratio': json.dumps({}),  # Could be expanded in future
                'phonetic_inventory': json.dumps({
                    'consonants': consonants,
                    'vowels': vowels
                }),
                'syllable_structure': syllable_structure,
                'modification_techniques': json.dumps({
                    'gemination': True,
                    'metathesis': False,
                    'lenition': False
                }),
                'naming_conventions': json.dumps({
                    'character': {'syllables': '2-3', 'suffix': ''},
                    'location': {'suffix': '-ar'}
                }),
                'themes': json.dumps(themes),
                'example_names': json.dumps(examples),
                'is_active': is_active
            }

            # Save to database
            if self.selected_rule and self.selected_rule.get('id'):
                # Update existing
                cursor = self.db_models.conn.cursor()
                cursor.execute("""
                    UPDATE cultural_rules
                    SET name = ?, source_languages = ?, blend_ratio = ?,
                        phonetic_inventory = ?, syllable_structure = ?,
                        modification_techniques = ?, naming_conventions = ?,
                        themes = ?, example_names = ?, is_active = ?
                    WHERE id = ?
                """, (
                    rule_data['name'], rule_data['source_languages'], rule_data['blend_ratio'],
                    rule_data['phonetic_inventory'], rule_data['syllable_structure'],
                    rule_data['modification_techniques'], rule_data['naming_conventions'],
                    rule_data['themes'], rule_data['example_names'], rule_data['is_active'],
                    self.selected_rule['id']
                ))
                self.db_models.conn.commit()
                self.app.notify(f"Updated cultural rule '{name}'")
            else:
                # Create new
                cursor = self.db_models.conn.cursor()
                cursor.execute("""
                    INSERT INTO cultural_rules (
                        name, source_languages, blend_ratio, phonetic_inventory,
                        syllable_structure, modification_techniques, naming_conventions,
                        themes, example_names, is_active
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    rule_data['name'], rule_data['source_languages'], rule_data['blend_ratio'],
                    rule_data['phonetic_inventory'], rule_data['syllable_structure'],
                    rule_data['modification_techniques'], rule_data['naming_conventions'],
                    rule_data['themes'], rule_data['example_names'], rule_data['is_active']
                ))
                self.db_models.conn.commit()
                self.app.notify(f"Created cultural rule '{name}'")

            # Refresh list and hide editor
            self.refresh_rules_list()
            self.hide_editor()

        except Exception as e:
            self.app.notify(f"Error saving rule: {str(e)}", severity="error")

    def _handle_delete_confirm(self, confirmed):
        """Handle delete confirmation."""
        if confirmed and self.selected_rule:
            try:
                cursor = self.db_models.conn.cursor()
                cursor.execute("DELETE FROM cultural_rules WHERE id = ?", (self.selected_rule['id'],))
                self.db_models.conn.commit()
                self.app.notify(f"Deleted cultural rule '{self.selected_rule['name']}'")
                self.selected_rule = None
                self.refresh_rules_list()
            except Exception as e:
                self.app.notify(f"Error deleting rule: {str(e)}", severity="error")
