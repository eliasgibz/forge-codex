"""
Main Textual application for Forge Codex.
"""

from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static, Select, Input, Button, ListView
from textual.containers import Container, Horizontal
from textual.binding import Binding
from textual.reactive import reactive

from ..database.schema import Database
from ..database.models import DatabaseModels
from .panels import EntityListPanel, EntityDetailPanel
from .modals import NameGeneratorModal, ConfirmDialog, NewCharacterModal


class ForgeCodexApp(App):
    """Main Forge Codex TUI application."""

    CSS = """
    Screen {
        background: $surface;
    }

    #main_container {
        width: 100%;
        height: 100%;
    }

    #left_panel {
        width: 30%;
        border-right: solid $primary;
        padding: 1;
    }

    #right_panel {
        width: 70%;
        padding: 1;
    }

    .section-header {
        margin-top: 1;
        margin-bottom: 0;
        color: $accent;
        text-style: bold;
    }

    .button-row {
        margin-top: 1;
        height: auto;
        width: 100%;
    }

    Button {
        margin: 0 1;
    }

    ListView {
        height: 20;
        border: solid $primary-background;
        margin-top: 1;
        margin-bottom: 1;
    }

    Input, Select, TextArea {
        margin-bottom: 1;
    }

    #detail_scroll {
        height: 100%;
    }

    #detail_content {
        padding: 1;
    }
    """

    BINDINGS = [
        Binding("ctrl+q", "quit", "Quit"),
        Binding("ctrl+n", "new_entity", "New"),
        Binding("ctrl+g", "generate_name", "Generate Name"),
        Binding("ctrl+s", "save_entity", "Save"),
        Binding("ctrl+e", "edit_entity", "Edit"),
        Binding("question_mark", "show_help", "Help"),
    ]

    TITLE = "Forge Codex - Box Giant Worldbuilding Tool"

    def __init__(self):
        super().__init__()
        self.db = None
        self.models = None
        self.current_entity_type = "characters"
        self.selected_entity_id = None
        self.categories = []
        self.boons = []
        self.cultural_rules = []

    def compose(self) -> ComposeResult:
        """Compose the application layout."""
        yield Header()

        with Horizontal(id="main_container"):
            yield EntityListPanel(id="left_panel")
            yield EntityDetailPanel(id="right_panel")

        yield Footer()

    def on_mount(self):
        """Initialize the application."""
        # Initialize database
        self.db = Database()
        self.db.initialize_database()
        self.models = DatabaseModels(self.db.conn)

        # Load initial data
        self.categories = self.models.categories.get_all()
        self.boons = self.models.boons.get_all()
        self.cultural_rules = self.models.cultural_rules.get_all()

        # Load initial entity list
        self.refresh_entity_list()

    def refresh_entity_list(self):
        """Refresh the entity list based on current filters."""
        left_panel = self.query_one("#left_panel", EntityListPanel)

        if self.current_entity_type == "characters":
            entities = self.models.characters.get_all()
        elif self.current_entity_type == "categories":
            entities = self.categories
        elif self.current_entity_type == "boons":
            entities = self.boons
        elif self.current_entity_type == "cultural_rules":
            entities = self.cultural_rules
        else:
            entities = []

        left_panel.update_entity_list(entities)

    def on_select_changed(self, event: Select.Changed) -> None:
        """Handle select dropdown changes."""
        if event.select.id == "entity_type_select":
            # Entity type changed
            type_map = {
                "characters": "characters",
                "categories": "categories",
                "boons": "boons",
                "cultural_rules": "cultural_rules"
            }
            self.current_entity_type = type_map.get(event.value, "characters")
            self.selected_entity_id = None
            self.refresh_entity_list()

            # Clear detail panel
            right_panel = self.query_one("#right_panel", EntityDetailPanel)
            right_panel.show_empty()

        elif event.select.id == "status_filter_select":
            # Status filter changed
            self.refresh_entity_list()

    def on_input_changed(self, event: Input.Changed) -> None:
        """Handle input changes."""
        if event.input.id == "search_input":
            # Search query changed
            self.refresh_entity_list()

    def on_list_view_selected(self, event) -> None:
        """Handle entity selection from list."""
        if event.list_view.id == "entity_list":
            selected_item = event.item

            if hasattr(selected_item, 'entity_id'):
                self.selected_entity_id = selected_item.entity_id
                self.show_entity_details(self.selected_entity_id)

    def show_entity_details(self, entity_id: int):
        """Show details for selected entity."""
        right_panel = self.query_one("#right_panel", EntityDetailPanel)

        if self.current_entity_type == "characters":
            character = self.models.characters.get(entity_id)
            if character:
                right_panel.show_character(character, self.categories, self.boons, editing=False)

        # TODO: Add other entity types

    def on_button_pressed(self, event) -> None:
        """Handle button presses."""
        button_id = event.button.id

        if button_id == "new_button":
            self.action_new_entity()

        elif button_id == "delete_button":
            self.action_delete_entity()

        elif button_id == "generate_name_button":
            self.action_generate_name()

        elif button_id == "edit_button":
            self.action_edit_entity()

        elif button_id == "save_button":
            self.action_save_entity()

        elif button_id == "cancel_button":
            self.action_cancel_edit()

    def action_new_entity(self):
        """Create a new entity."""
        if self.current_entity_type == "characters":
            self.push_screen(
                NewCharacterModal(self.categories, self.cultural_rules),
                self._handle_new_character
            )

    def _handle_new_character(self, data):
        """Handle new character creation."""
        if data:
            try:
                char_id = self.models.characters.create(data)
                self.refresh_entity_list()
                self.selected_entity_id = char_id
                self.show_entity_details(char_id)
                self.notify(f"Character '{data['name']}' created successfully!")
            except Exception as e:
                self.notify(f"Error creating character: {str(e)}", severity="error")

    def action_delete_entity(self):
        """Delete the selected entity."""
        if not self.selected_entity_id:
            self.notify("No entity selected", severity="warning")
            return

        if self.current_entity_type == "characters":
            character = self.models.characters.get(self.selected_entity_id)
            if character:
                self.push_screen(
                    ConfirmDialog(f"Delete character '{character['name']}'?"),
                    self._handle_delete_confirm
                )

    def _handle_delete_confirm(self, confirmed):
        """Handle delete confirmation."""
        if confirmed and self.selected_entity_id:
            try:
                if self.current_entity_type == "characters":
                    self.models.characters.delete(self.selected_entity_id)
                    self.notify("Character deleted")

                self.selected_entity_id = None
                self.refresh_entity_list()

                # Clear detail panel
                right_panel = self.query_one("#right_panel", EntityDetailPanel)
                right_panel.show_empty()

            except Exception as e:
                self.notify(f"Error deleting: {str(e)}", severity="error")

    def action_generate_name(self):
        """Open name generator modal."""
        if not self.cultural_rules:
            self.notify("No cultural rules available", severity="warning")
            return

        self.push_screen(
            NameGeneratorModal(self.cultural_rules, self.current_entity_type),
            self._handle_generated_name
        )

    def _handle_generated_name(self, name):
        """Handle generated name from modal."""
        if name:
            self.notify(f"Generated name: {name}")
            # TODO: Apply to current entity if in edit mode

    def action_edit_entity(self):
        """Enter edit mode for selected entity."""
        if not self.selected_entity_id:
            self.notify("No entity selected", severity="warning")
            return

        right_panel = self.query_one("#right_panel", EntityDetailPanel)

        if self.current_entity_type == "characters":
            character = self.models.characters.get(self.selected_entity_id)
            if character:
                right_panel.show_character(character, self.categories, self.boons, editing=True)

    def action_save_entity(self):
        """Save the entity being edited."""
        right_panel = self.query_one("#right_panel", EntityDetailPanel)

        if not right_panel.editing:
            return

        # Get form data
        form_data = right_panel.get_form_data()

        if not form_data:
            self.notify("Invalid form data", severity="error")
            return

        try:
            if self.current_entity_type == "characters":
                self.models.characters.update(self.selected_entity_id, form_data)
                self.notify("Character saved successfully!")

            # Refresh and show updated entity
            self.refresh_entity_list()
            self.show_entity_details(self.selected_entity_id)

        except Exception as e:
            self.notify(f"Error saving: {str(e)}", severity="error")

    def action_cancel_edit(self):
        """Cancel editing and return to view mode."""
        if self.selected_entity_id:
            self.show_entity_details(self.selected_entity_id)

    def action_show_help(self):
        """Show help dialog."""
        help_text = """
KEYBOARD SHORTCUTS:

Ctrl+N  - Create new entity
Ctrl+E  - Edit selected entity
Ctrl+S  - Save changes
Ctrl+G  - Generate name
Ctrl+Q  - Quit application
?       - Show this help

NAVIGATION:

Tab     - Switch between panels
Arrows  - Navigate lists
Enter   - Select item
        """
        self.notify(help_text)

    def action_quit(self):
        """Quit the application."""
        if self.db:
            self.db.close()
        self.exit()


def run():
    """Run the Forge Codex application."""
    app = ForgeCodexApp()
    app.run()
