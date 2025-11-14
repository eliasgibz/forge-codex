"""
Main Textual application for Forge Codex.
"""

from textual.app import App, ComposeResult
# CRITICAL: Select must be imported - used in on_select_changed method (line 160)
from textual.widgets import Header, Footer, Static, Select, Input
from textual.containers import Container, Horizontal
from textual.binding import Binding
from textual.reactive import reactive

from ..database.schema import Database
from ..database.models import DatabaseModels
from .panels import EntityListPanel, EntityDetailPanel
from .modals import (NameGeneratorModal, ConfirmDialog, NewCharacterModal,
                     UniversalEntityModal, ExportModal, HelpModal, CulturalRulesManagerModal)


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
        Binding("ctrl+t", "show_timeline", "Timeline"),
        Binding("ctrl+r", "show_relationships", "Relationships"),
        Binding("ctrl+h", "show_version_history", "History"),
        Binding("ctrl+x", "export_data", "Export"),
        Binding("f1", "show_help", "Help"),
        Binding("f2", "show_settings", "Settings"),
    ]

    TITLE = "Forge Codex - Box Giant Worldbuilding Tool"

    def __init__(self):
        super().__init__()
        self.db = None
        self.models = None
        self.current_entity_type = "characters"
        self.current_view = "entities"  # entities, timeline, relationships, settings, help
        self.selected_entity_id = None
        self.categories = []
        self.boons = []
        self.cultural_rules = []
        self.locations = []

    def compose(self) -> ComposeResult:
        """Compose the application layout."""
        yield Header()

        with Horizontal(id="main_container"):
            yield EntityListPanel(id="left_panel")
            yield EntityDetailPanel(id="right_panel")

        yield Footer()

    def on_mount(self):
        """Initialize the application."""
        try:
            # Initialize database
            self.db = Database()
            self.db.initialize_database()
            self.models = DatabaseModels(self.db.conn)

            # Load initial data
            self.categories = self.models.categories.get_all()
            self.boons = self.models.boons.get_all()
            self.cultural_rules = self.models.cultural_rules.get_all()
            self.locations = self.models.locations.get_all()

            # Load initial entity list
            self.refresh_entity_list()
        except Exception as e:
            self.notify(f"Error initializing application: {str(e)}", severity="error")

    def refresh_entity_list(self):
        """Refresh the entity list based on current filters."""
        try:
            left_panel = self.query_one("#left_panel", EntityListPanel)

            entity_type_map = {
                "characters": lambda: self.models.characters.get_all(),
                "locations": lambda: self.models.locations.get_all(),
                "materials": lambda: self.models.materials.get_all(),
                "creatures": lambda: self.models.creatures.get_all(),
                "factions": lambda: self.models.factions.get_all(),
                "concepts": lambda: self.models.concepts.get_all(),
                "events": lambda: self.models.events.get_all(),
                "categories": lambda: self.categories,
                "boons": lambda: self.boons,
                "cultural_rules": lambda: self.cultural_rules,
            }

            getter = entity_type_map.get(self.current_entity_type, lambda: [])
            entities = getter()
            left_panel.update_entity_list(entities)
        except Exception as e:
            self.notify(f"Error refreshing list: {str(e)}", severity="error")

    def on_select_changed(self, event: Select.Changed) -> None:
        """Handle select dropdown changes."""
        if event.select.id == "entity_type_select":
            # Entity type changed - map all valid entity types
            # CRITICAL: All entity types from Select widget must be mapped here
            type_map = {
                "characters": "characters",
                "locations": "locations",
                "materials": "materials",
                "creatures": "creatures",
                "factions": "factions",
                "concepts": "concepts",
                "events": "events",
                "categories": "categories",
                "boons": "boons",
                "separator1": "characters"  # Fallback for separator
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

        elif button_id == "manage_cultural_rules_button":
            self.action_manage_cultural_rules()

        elif button_id == "edit_button":
            self.action_edit_entity()

        elif button_id == "save_button":
            self.action_save_entity()

        elif button_id == "cancel_button":
            self.action_cancel_edit()

    def action_new_entity(self):
        """Create a new entity."""
        try:
            if self.current_entity_type == "characters":
                self.push_screen(
                    NewCharacterModal(self.categories, self.cultural_rules),
                    self._handle_new_character
                )
            elif self.current_entity_type in ["locations", "materials", "creatures", "factions", "concepts", "events"]:
                self.push_screen(
                    UniversalEntityModal(
                        self.current_entity_type,
                        self.cultural_rules,
                        self.locations,
                        self.categories
                    ),
                    self._handle_new_universal_entity
                )
            else:
                self.notify(f"Creating {self.current_entity_type} not yet supported", severity="warning")
        except Exception as e:
            self.notify(f"Error creating entity: {str(e)}", severity="error")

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

    def _handle_new_universal_entity(self, data):
        """Handle new universal entity creation."""
        if data:
            try:
                entity_type = self.current_entity_type
                model_map = {
                    "locations": self.models.locations,
                    "materials": self.models.materials,
                    "creatures": self.models.creatures,
                    "factions": self.models.factions,
                    "concepts": self.models.concepts,
                    "events": self.models.events,
                }

                model = model_map.get(entity_type)
                if model:
                    entity_id = model.create(data)

                    # Create version snapshot
                    self.models.version_history.create_snapshot(
                        entity_type,
                        entity_id,
                        data,
                        f"Created {entity_type}"
                    )

                    self.refresh_entity_list()
                    self.selected_entity_id = entity_id
                    self.notify(f"{entity_type.capitalize()} '{data['name']}' created successfully!")
                else:
                    self.notify(f"Unknown entity type: {entity_type}", severity="error")
            except Exception as e:
                self.notify(f"Error creating entity: {str(e)}", severity="error")

    def action_export_data(self):
        """Export data."""
        try:
            self.push_screen(
                ExportModal(self.current_entity_type),
                self._handle_export
            )
        except Exception as e:
            self.notify(f"Error opening export dialog: {str(e)}", severity="error")

    def _handle_export(self, result):
        """Handle export data."""
        if result:
            try:
                from ..utils.export import (export_entity_to_markdown, export_entities_to_markdown,
                                           export_entity_to_html, export_entities_to_json, export_all_data)

                format_type, scope = result

                if scope == "all":
                    # Export all data
                    if format_type == "json":
                        content = export_all_data(self.models)
                        filename = f"forge_codex_all_data.json"
                    else:
                        self.notify("Full export only supports JSON format", severity="warning")
                        return
                else:
                    # Get entities based on scope
                    if scope == "type":
                        # Get all entities of current type
                        entity_type_map = {
                            "characters": lambda: self.models.characters.get_all(),
                            "locations": lambda: self.models.locations.get_all(),
                            "materials": lambda: self.models.materials.get_all(),
                            "creatures": lambda: self.models.creatures.get_all(),
                            "factions": lambda: self.models.factions.get_all(),
                            "concepts": lambda: self.models.concepts.get_all(),
                            "events": lambda: self.models.events.get_all(),
                        }
                        getter = entity_type_map.get(self.current_entity_type, lambda: [])
                        entities = getter()
                    else:
                        # Export selected entity only
                        if not self.selected_entity_id:
                            self.notify("No entity selected", severity="warning")
                            return
                        entities = [self._get_selected_entity()]

                    # Generate export content
                    if format_type == "markdown":
                        if scope == "selection":
                            from ..utils.export import export_entity_to_markdown
                            content = export_entity_to_markdown(entities[0], self.current_entity_type)
                        else:
                            content = export_entities_to_markdown(entities, self.current_entity_type)
                        filename = f"forge_codex_{self.current_entity_type}.md"
                    elif format_type == "html":
                        from ..utils.export import export_entity_to_html
                        content = export_entity_to_html(entities[0], self.current_entity_type)
                        filename = f"forge_codex_{entities[0].get('name', 'entity')}.html"
                    elif format_type == "json":
                        content = export_entities_to_json(entities, self.current_entity_type)
                        filename = f"forge_codex_{self.current_entity_type}.json"

                # Save to file
                import os
                export_dir = os.path.expanduser("~/forge_codex_exports")
                os.makedirs(export_dir, exist_ok=True)
                filepath = os.path.join(export_dir, filename)

                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(content)

                self.notify(f"Exported to: {filepath}", severity="information")
            except Exception as e:
                self.notify(f"Error exporting: {str(e)}", severity="error")

    def _get_selected_entity(self):
        """Get the currently selected entity."""
        if not self.selected_entity_id:
            return None

        model_map = {
            "characters": self.models.characters,
            "locations": self.models.locations,
            "materials": self.models.materials,
            "creatures": self.models.creatures,
            "factions": self.models.factions,
            "concepts": self.models.concepts,
            "events": self.models.events,
        }

        model = model_map.get(self.current_entity_type)
        if model:
            return model.get(self.selected_entity_id)
        return None

    def action_show_timeline(self):
        """Show timeline view."""
        self.notify("Timeline view - Coming in future update!", severity="information")

    def action_show_relationships(self):
        """Show relationships view."""
        if not self.selected_entity_id:
            self.notify("Select an entity to view relationships", severity="warning")
            return

        try:
            relationships = self.models.relationships.get_for_entity(
                self.current_entity_type,
                self.selected_entity_id
            )
            self.notify(f"Found {len(relationships)} relationships", severity="information")
        except Exception as e:
            self.notify(f"Error loading relationships: {str(e)}", severity="error")

    def action_show_version_history(self):
        """Show version history."""
        if not self.selected_entity_id:
            self.notify("Select an entity to view history", severity="warning")
            return

        try:
            history = self.models.version_history.get_history(
                self.current_entity_type,
                self.selected_entity_id
            )
            self.notify(f"Found {len(history)} versions", severity="information")
        except Exception as e:
            self.notify(f"Error loading history: {str(e)}", severity="error")

    def action_show_settings(self):
        """Show settings screen."""
        self.notify("Settings - Coming in future update!", severity="information")

    def action_show_help(self):
        """Show help dialog."""
        try:
            self.push_screen(HelpModal())
        except Exception as e:
            self.notify(f"Error opening help: {str(e)}", severity="error")

    def action_manage_cultural_rules(self):
        """Open the Cultural Rules manager."""
        try:
            self.push_screen(
                CulturalRulesManagerModal(self.models),
                self._handle_cultural_rules_updated
            )
        except Exception as e:
            self.notify(f"Error opening Cultural Rules manager: {str(e)}", severity="error")

    def _handle_cultural_rules_updated(self, updated):
        """Handle cultural rules being updated."""
        if updated:
            # Reload cultural rules
            self.cultural_rules = self.models.cultural_rules.get_all()
            self.notify("Cultural rules updated", severity="information")

    def action_quit(self):
        """Quit the application."""
        if self.db:
            self.db.close()
        self.exit()


def run():
    """Run the Forge Codex application."""
    app = ForgeCodexApp()
    app.run()
