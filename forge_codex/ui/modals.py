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
