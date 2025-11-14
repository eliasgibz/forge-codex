"""
Main UI panels for Forge Codex.
Left panel: Entity list with filters and search.
Right panel: Entity details and editor.
"""

from textual.widgets import Static, Button, Input, Select, TextArea, Label, ListView, ListItem
from textual.containers import Container, Vertical, Horizontal, ScrollableContainer
from textual.app import ComposeResult
from textual.reactive import reactive
from rich.text import Text
from typing import List, Dict, Optional


class EntityListPanel(Container):
    """Left panel showing list of entities with filters."""

    entity_type = reactive("Characters")
    status_filter = reactive("all")
    search_query = reactive("")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.entities = []
        self.selected_entity_id = None

    def compose(self) -> ComposeResult:
        """Compose the entity list panel."""
        with Vertical():
            yield Label("ENTITY TYPE", classes="section-header")
            yield Select(
                options=[
                    ("Characters", "characters"),
                    ("Locations", "locations"),
                    ("Materials", "materials"),
                    ("Creatures", "creatures"),
                    ("Factions", "factions"),
                    ("Concepts", "concepts"),
                    ("Events", "events"),
                    ("---", "separator1"),
                    ("Categories", "categories"),
                    ("Boons", "boons")
                ],
                value="characters",
                id="entity_type_select"
            )

            yield Label("FILTER", classes="section-header")
            yield Select(
                options=[
                    ("All", "all"),
                    ("Draft", "draft"),
                    ("In Progress", "in-progress"),
                    ("Complete", "complete")
                ],
                value="all",
                id="status_filter_select"
            )

            yield Label("SEARCH", classes="section-header")
            yield Input(placeholder="Search entities...", id="search_input")

            yield Label("ENTITIES", classes="section-header")
            yield ListView(id="entity_list")

            with Horizontal(classes="button-row"):
                yield Button("New", variant="primary", id="new_button")
                yield Button("Delete", variant="error", id="delete_button")

            yield Button("Generate Name", variant="success", id="generate_name_button")
            yield Button("Manage Cultural Rules", id="manage_cultural_rules_button")

    def update_entity_list(self, entities: List[Dict]):
        """Update the displayed entity list."""
        self.entities = entities
        list_view = self.query_one("#entity_list", ListView)
        list_view.clear()

        for entity in entities:
            # Create list item with status indicator
            status = entity.get('status', 'draft')
            status_dots = {
                'draft': '○',
                'in-progress': '◐',
                'complete': '●'
            }
            dot = status_dots.get(status, '○')

            item = ListItem(Label(f"{dot} {entity.get('name', 'Unnamed')}"))
            item.entity_id = entity.get('id')
            list_view.append(item)


class EntityDetailPanel(Container):
    """Right panel showing entity details and editor."""

    editing = reactive(False)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_entity = None
        self.entity_type = "characters"

    def compose(self) -> ComposeResult:
        """Compose the entity detail panel."""
        yield ScrollableContainer(
            Static("Select an entity to view details", id="detail_content"),
            id="detail_scroll"
        )

        with Horizontal(classes="button-row"):
            yield Button("Edit", variant="primary", id="edit_button")
            yield Button("Save", variant="success", id="save_button", disabled=True)
            yield Button("Cancel", id="cancel_button", disabled=True)

    def show_character(self, character: Dict, categories: List[Dict], boons: List[Dict], editing: bool = False):
        """Show character details."""
        self.current_entity = character
        self.editing = editing

        # Build the detail view
        content = self._build_character_view(character, categories, boons, editing)

        # Update the detail content
        detail_scroll = self.query_one("#detail_scroll", ScrollableContainer)
        detail_scroll.remove_children()
        detail_scroll.mount(content)

        # Update button states
        self.query_one("#edit_button").disabled = editing
        self.query_one("#save_button").disabled = not editing
        self.query_one("#cancel_button").disabled = not editing

    def _build_character_view(self, character: Dict, categories: List[Dict], boons: List[Dict], editing: bool) -> Container:
        """Build the character view/edit form."""
        if not editing:
            # View mode
            return self._build_character_view_mode(character, categories, boons)
        else:
            # Edit mode
            return self._build_character_edit_mode(character, categories, boons)

    def _build_character_view_mode(self, character: Dict, categories: List[Dict], boons: List[Dict]) -> Container:
        """Build character view mode (read-only)."""
        container = Vertical(id="detail_content")

        # Name
        name_text = Text()
        name_text.append(character.get('name', 'Unnamed'), style="bold cyan")
        container.mount(Static(name_text))

        # Status badge
        status = character.get('status', 'draft')
        status_text = Text()
        status_text.append(f"[{status.upper()}]", style=f"bold {'yellow' if status == 'draft' else 'green' if status == 'complete' else 'blue'}")
        container.mount(Static(status_text))

        container.mount(Static(""))  # Spacer

        # Power category
        cat_id = character.get('power_category_id')
        if cat_id:
            cat = next((c for c in categories if c['id'] == cat_id), None)
            if cat:
                container.mount(Static(f"Category: {cat['name']} ({cat['god_template']})"))

        # Peak and Core levels
        peak = character.get('peak_level', 0)
        core = character.get('soul_core_level', 0)
        container.mount(Static(f"Peak Level: {peak}  |  Soul Core: {core}"))

        # Known boons
        known_boon_ids = character.get('known_boons', [])
        if known_boon_ids:
            container.mount(Static("Known Boons:"))
            for boon_id in known_boon_ids:
                boon = next((b for b in boons if b['id'] == boon_id), None)
                if boon:
                    container.mount(Static(f"  • {boon['name']} (Peak {boon['peak_required']})"))

        # Has runes
        has_runes = character.get('has_runes', 0)
        container.mount(Static(f"Has Runes: {'Yes' if has_runes else 'No'}"))

        # Tags
        tags = character.get('tags', '')
        if tags:
            container.mount(Static(f"Tags: {tags}"))

        # Notes
        notes = character.get('notes', '')
        if notes:
            container.mount(Static(""))  # Spacer
            container.mount(Static("Notes:", style="bold"))
            container.mount(Static(notes))

        return container

    def _build_character_edit_mode(self, character: Dict, categories: List[Dict], boons: List[Dict]) -> Container:
        """Build character edit mode (form inputs)."""
        container = Vertical(id="detail_content")

        # Name
        container.mount(Label("Name:"))
        container.mount(Input(value=character.get('name', ''), id="edit_name"))

        # Category
        container.mount(Label("Power Category:"))
        cat_options = [("None", None)] + [(c['name'], c['id']) for c in categories]
        current_cat = character.get('power_category_id')
        container.mount(Select(options=cat_options, value=current_cat, id="edit_category"))

        # Peak level
        container.mount(Label("Peak Level (1-7):"))
        container.mount(Input(value=str(character.get('peak_level', 1)), id="edit_peak", type="integer"))

        # Soul core level
        container.mount(Label("Soul Core Level (1-10):"))
        container.mount(Input(value=str(character.get('soul_core_level', 1)), id="edit_core", type="integer"))

        # Status
        container.mount(Label("Status:"))
        container.mount(Select(
            options=[
                ("Draft", "draft"),
                ("In Progress", "in-progress"),
                ("Complete", "complete")
            ],
            value=character.get('status', 'draft'),
            id="edit_status"
        ))

        # Has runes
        container.mount(Label("Has Runes:"))
        # Note: Textual doesn't have Checkbox in Select, we'll use a Select for now
        container.mount(Select(
            options=[("No", 0), ("Yes", 1)],
            value=character.get('has_runes', 0),
            id="edit_runes"
        ))

        # Tags
        container.mount(Label("Tags (comma-separated):"))
        container.mount(Input(value=character.get('tags', ''), id="edit_tags"))

        # Notes
        container.mount(Label("Notes:"))
        container.mount(TextArea(text=character.get('notes', ''), id="edit_notes"))

        return container

    def show_empty(self):
        """Show empty state."""
        detail_scroll = self.query_one("#detail_scroll", ScrollableContainer)
        detail_scroll.remove_children()
        # CRITICAL: No ID here to prevent duplicate ID errors when called multiple times
        detail_scroll.mount(Static("Select an entity to view details"))

        self.query_one("#edit_button").disabled = True
        self.query_one("#save_button").disabled = True
        self.query_one("#cancel_button").disabled = True

    def get_form_data(self) -> Dict:
        """Extract form data from edit mode."""
        if not self.editing:
            return {}

        try:
            data = {
                'name': self.query_one("#edit_name", Input).value,
                'power_category_id': self.query_one("#edit_category", Select).value,
                'peak_level': int(self.query_one("#edit_peak", Input).value or 1),
                'soul_core_level': int(self.query_one("#edit_core", Input).value or 1),
                'status': self.query_one("#edit_status", Select).value,
                'has_runes': self.query_one("#edit_runes", Select).value,
                'tags': self.query_one("#edit_tags", Input).value,
                'notes': self.query_one("#edit_notes", TextArea).text,
            }
            return data
        except Exception as e:
            return {}
