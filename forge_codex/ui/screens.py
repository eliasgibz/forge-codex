"""
Screen definitions for Forge Codex.
Multi-screen UI flow for project management and worldbuilding.
"""

from textual.screen import Screen
from textual.widgets import Static, Button, Input, Label, ListView, ListItem, Select
from textual.containers import Container, Vertical, Horizontal, ScrollableContainer, Grid
from textual.app import ComposeResult
from textual.binding import Binding
from rich.text import Text
from typing import List, Dict, Optional
from datetime import datetime

from .icons import get_entity_icon, get_mode_icon, get_action_icon, get_status_icon


class ProjectSelectionScreen(Screen):
    """Initial screen for selecting or creating a project."""

    BINDINGS = [
        Binding("ctrl+n", "new_project", "New Project"),
        Binding("ctrl+q", "quit", "Quit"),
    ]

    CSS = """
    ProjectSelectionScreen {
        background: $surface;
        align: center middle;
    }

    #project_container {
        width: 80;
        height: auto;
        border: solid $primary;
        padding: 2;
    }

    .title {
        text-align: center;
        color: $accent;
        text-style: bold;
        margin-bottom: 1;
    }

    .project-card {
        border: solid $primary-background;
        padding: 1;
        margin: 1 0;
        height: auto;
    }

    .project-name {
        text-style: bold;
        color: $accent;
    }

    .project-stats {
        color: $text-muted;
    }

    Button {
        margin: 0 1;
    }

    ListView {
        height: auto;
        max-height: 15;
        border: solid $primary-background;
        margin: 1 0;
    }
    """

    def __init__(self, project_manager):
        super().__init__()
        self.project_manager = project_manager
        self.projects = []

    def compose(self) -> ComposeResult:
        """Compose project selection screen."""
        with Container(id="project_container"):
            yield Static("🔨 FORGE CODEX", classes="title")
            yield Static("SELECT PROJECT", classes="title")
            yield Static("")

            yield ListView(id="project_list")

            yield Static("")
            with Horizontal():
                yield Button("➕ Create New Project", id="new_project_btn", variant="success")
                yield Button("Open", id="open_project_btn", variant="primary")
                yield Button("Delete", id="delete_project_btn", variant="error")

    def on_mount(self):
        """Load projects when screen mounts."""
        self.load_projects()

    def load_projects(self):
        """Load and display all projects."""
        self.projects = self.project_manager.get_all_projects()
        list_view = self.query_one("#project_list", ListView)
        list_view.clear()

        for project in self.projects:
            # Get stats
            stats = self.project_manager.get_project_stats(project['database_path'])
            total_entities = sum(stats.values())

            # Format last edited
            last_accessed = datetime.fromisoformat(project['last_accessed'])
            time_diff = datetime.now() - last_accessed
            if time_diff.days == 0:
                if time_diff.seconds < 3600:
                    time_str = f"{time_diff.seconds // 60}m ago"
                else:
                    time_str = f"{time_diff.seconds // 3600}h ago"
            else:
                time_str = f"{time_diff.days}d ago"

            # Create list item
            text = Text()
            text.append(f"📚 {project['name']}\n", style="bold cyan")
            if project['description']:
                text.append(f"   {project['description']}\n", style="dim")
            text.append(f"   {total_entities} entities • Last edited: {time_str}", style="dim")

            item = ListItem(Static(text))
            item.project_id = project['id']
            list_view.append(item)

        if not self.projects:
            # Show empty state
            item = ListItem(Label("No projects yet. Create your first project!"))
            list_view.append(item)

    def on_button_pressed(self, event: Button.Pressed):
        """Handle button presses."""
        if event.button.id == "new_project_btn":
            self.action_new_project()
        elif event.button.id == "open_project_btn":
            self.action_open_project()
        elif event.button.id == "delete_project_btn":
            self.action_delete_project()

    def on_list_view_selected(self, event: ListView.Selected):
        """Handle project selection."""
        # Auto-open on select
        if hasattr(event.item, 'project_id'):
            self.open_project(event.item.project_id)

    def action_new_project(self):
        """Show new project creation dialog."""
        self.app.push_screen(NewProjectDialog(self.project_manager), self.on_project_created)

    def on_project_created(self, project_id: int):
        """Handle project creation."""
        if project_id:
            self.load_projects()
            self.open_project(project_id)

    def action_open_project(self):
        """Open selected project."""
        list_view = self.query_one("#project_list", ListView)
        if list_view.highlighted_child and hasattr(list_view.highlighted_child, 'project_id'):
            self.open_project(list_view.highlighted_child.project_id)

    def open_project(self, project_id: int):
        """Open a project."""
        project = self.project_manager.get_project(project_id)
        if project:
            self.project_manager.update_last_accessed(project_id)
            self.app.push_screen(ProjectDashboardScreen(project, self.project_manager))

    def action_delete_project(self):
        """Delete selected project."""
        list_view = self.query_one("#project_list", ListView)
        if list_view.highlighted_child and hasattr(list_view.highlighted_child, 'project_id'):
            project_id = list_view.highlighted_child.project_id
            project = self.project_manager.get_project(project_id)
            if project:
                self.app.push_screen(
                    ConfirmDialog(f"Delete project '{project['name']}'? This cannot be undone."),
                    lambda confirmed: self.on_delete_confirmed(confirmed, project_id)
                )

    def on_delete_confirmed(self, confirmed: bool, project_id: int):
        """Handle delete confirmation."""
        if confirmed:
            self.project_manager.delete_project(project_id)
            self.load_projects()

    def action_quit(self):
        """Quit application."""
        self.app.exit()


class NewProjectDialog(Screen):
    """Dialog for creating a new project."""

    CSS = """
    NewProjectDialog {
        align: center middle;
    }

    #dialog {
        width: 60;
        height: auto;
        border: thick $primary;
        background: $surface;
        padding: 2;
    }

    Input, TextArea {
        margin: 1 0;
    }

    Button {
        margin: 0 1;
    }
    """

    def __init__(self, project_manager):
        super().__init__()
        self.project_manager = project_manager

    def compose(self) -> ComposeResult:
        """Compose dialog."""
        with Container(id="dialog"):
            yield Label("CREATE NEW PROJECT", classes="title")
            yield Static("")
            yield Label("Project Name:")
            yield Input(placeholder="My Worldbuilding Project", id="project_name")
            yield Label("Description (optional):")
            yield Input(placeholder="A brief description...", id="project_description")
            yield Static("")
            with Horizontal():
                yield Button("Create", variant="success", id="create_btn")
                yield Button("Cancel", id="cancel_btn")

    def on_button_pressed(self, event: Button.Pressed):
        """Handle button presses."""
        if event.button.id == "create_btn":
            name = self.query_one("#project_name", Input).value
            description = self.query_one("#project_description", Input).value

            if not name:
                self.app.notify("Project name is required", severity="error")
                return

            try:
                project_id = self.project_manager.create_project(name, description)
                self.dismiss(project_id)
            except Exception as e:
                self.app.notify(f"Error creating project: {str(e)}", severity="error")

        elif event.button.id == "cancel_btn":
            self.dismiss(None)


class ConfirmDialog(Screen):
    """Confirmation dialog."""

    CSS = """
    ConfirmDialog {
        align: center middle;
    }

    #dialog {
        width: 50;
        height: auto;
        border: thick $primary;
        background: $surface;
        padding: 2;
    }

    .message {
        text-align: center;
        margin: 2 0;
    }

    Button {
        margin: 0 1;
    }
    """

    def __init__(self, message: str):
        super().__init__()
        self.message = message

    def compose(self) -> ComposeResult:
        """Compose dialog."""
        with Container(id="dialog"):
            yield Static(self.message, classes="message")
            with Horizontal():
                yield Button("Yes", variant="error", id="yes_btn")
                yield Button("No", variant="primary", id="no_btn")

    def on_button_pressed(self, event: Button.Pressed):
        """Handle button presses."""
        if event.button.id == "yes_btn":
            self.dismiss(True)
        else:
            self.dismiss(False)


class ProjectDashboardScreen(Screen):
    """Main dashboard for a project showing stats and mode selection."""

    BINDINGS = [
        Binding("ctrl+1", "worldbuilding_mode", "Worldbuilding"),
        Binding("ctrl+2", "database_mode", "Database"),
        Binding("ctrl+h", "go_home", "Projects"),
        Binding("ctrl+q", "quit", "Quit"),
    ]

    CSS = """
    ProjectDashboardScreen {
        background: $surface;
    }

    #dashboard_container {
        width: 100%;
        height: 100%;
        padding: 2;
    }

    .header {
        text-align: center;
        color: $accent;
        text-style: bold;
        margin-bottom: 2;
    }

    .mode-button {
        width: 40;
        height: 10;
        border: solid $primary;
        padding: 2;
        margin: 1;
    }

    .mode-icon {
        text-align: center;
        font-size: 3;
    }

    .mode-title {
        text-align: center;
        text-style: bold;
        color: $accent;
    }

    .stats-grid {
        grid-size: 4;
        grid-gutter: 1;
        margin: 2 0;
    }

    .stat-card {
        border: solid $primary-background;
        padding: 1;
        height: 4;
    }

    Button {
        margin: 1;
    }
    """

    def __init__(self, project: Dict, project_manager):
        super().__init__()
        self.project = project
        self.project_manager = project_manager

    def compose(self) -> ComposeResult:
        """Compose dashboard."""
        with ScrollableContainer(id="dashboard_container"):
            yield Static(f"🔨 FORGE CODEX › {self.project['name']}", classes="header")

            # Mode selection
            with Horizontal():
                yield Button(
                    f"{get_mode_icon('worldbuilding')} WORLDBUILDING\n(CREATE)",
                    id="worldbuilding_btn",
                    variant="primary",
                    classes="mode-button"
                )
                yield Button(
                    f"{get_mode_icon('database')} DATABASE\n(BROWSE)",
                    id="database_btn",
                    variant="primary",
                    classes="mode-button"
                )

            # Stats
            yield Static("")
            yield Static("QUICK STATS", classes="header")

            # Get project stats
            stats = self.project_manager.get_project_stats(self.project['database_path'])

            # Use context manager to properly mount children
            with Grid(classes="stats-grid"):
                for entity_type, count in stats.items():
                    icon = get_entity_icon(entity_type)
                    yield Static(f"{icon} {count} {entity_type.title()}", classes="stat-card")

            # Quick actions
            yield Static("")
            yield Static("QUICK ACTIONS", classes="header")
            with Horizontal():
                yield Button(f"{get_entity_icon('characters')} New Character", id="new_character_btn")
                yield Button(f"{get_entity_icon('locations')} New Location", id="new_location_btn")
                yield Button(f"{get_entity_icon('materials')} New Material", id="new_material_btn")

            yield Static("")
            with Horizontal():
                yield Button(f"{get_mode_icon('dashboard')} Back to Projects", id="back_btn")

    def on_button_pressed(self, event: Button.Pressed):
        """Handle button presses."""
        if event.button.id == "worldbuilding_btn":
            self.action_worldbuilding_mode()
        elif event.button.id == "database_btn":
            self.action_database_mode()
        elif event.button.id == "back_btn":
            self.action_go_home()
        elif event.button.id.startswith("new_"):
            # Quick action - open worldbuilding mode with entity type
            entity_type = event.button.id.replace("new_", "").replace("_btn", "") + "s"
            self.app.push_screen(WorldbuildingModeScreen(self.project, self.project_manager, entity_type))

    def action_worldbuilding_mode(self):
        """Enter worldbuilding mode."""
        self.app.push_screen(WorldbuildingModeScreen(self.project, self.project_manager))

    def action_database_mode(self):
        """Enter database mode."""
        self.app.push_screen(DatabaseModeScreen(self.project, self.project_manager))

    def action_go_home(self):
        """Return to project selection."""
        self.dismiss()

    def action_quit(self):
        """Quit application."""
        self.app.exit()


class WorldbuildingModeScreen(Screen):
    """Worldbuilding mode - creation interface."""

    BINDINGS = [
        Binding("ctrl+2", "database_mode", "Database"),
        Binding("ctrl+h", "go_dashboard", "Dashboard"),
        Binding("escape", "go_back", "Back"),
    ]

    CSS = """
    WorldbuildingModeScreen {
        background: $surface;
    }

    #worldbuilding_container {
        width: 100%;
        height: 100%;
        padding: 2;
    }

    .header {
        text-align: center;
        color: $accent;
        text-style: bold;
        margin-bottom: 2;
    }

    .entity-grid {
        grid-size: 4;
        grid-gutter: 1;
        margin: 2 0;
    }

    .entity-card {
        border: solid $primary;
        padding: 2;
        height: 8;
        content-align: center middle;
    }

    .entity-card:hover {
        border: solid $accent;
        background: $primary-background;
    }

    .entity-icon {
        text-align: center;
        font-size: 2;
    }

    .entity-label {
        text-align: center;
        text-style: bold;
        margin-top: 1;
    }
    """

    def __init__(self, project: Dict, project_manager, preselect_type: str = None):
        super().__init__()
        self.project = project
        self.project_manager = project_manager
        self.preselect_type = preselect_type

    def compose(self) -> ComposeResult:
        """Compose worldbuilding mode."""
        with ScrollableContainer(id="worldbuilding_container"):
            yield Static(
                f"🔨 {self.project['name']} › {get_mode_icon('worldbuilding')} WORLDBUILDING",
                classes="header"
            )
            yield Static("WHAT DO YOU WANT TO CREATE?", classes="header")

            # Entity type grid
            entity_types = [
                ('characters', 'CHARACTER', 'Create a person'),
                ('locations', 'LOCATION', 'Build a place'),
                ('materials', 'MATERIAL', 'Forge a resource'),
                ('creatures', 'CREATURE', 'Design a beast'),
                ('factions', 'FACTION', 'Form a group'),
                ('concepts', 'CONCEPT', 'Define an idea'),
                ('events', 'EVENT', 'Record history'),
            ]

            # Use context manager to properly mount children
            with Grid(classes="entity-grid"):
                for entity_type, label, tooltip in entity_types:
                    icon = get_entity_icon(entity_type)
                    yield Button(
                        f"{icon}\n{label}",
                        id=f"create_{entity_type}",
                        classes="entity-card"
                    )

            # Tools
            yield Static("")
            yield Static("TOOLS", classes="header")
            with Horizontal():
                yield Button(f"{get_entity_icon('cultural_rules')} Cultural Rules", id="cultural_rules_btn")
                yield Button(f"{get_action_icon('generate')} Quick Name Generator", id="name_gen_btn")
                yield Button(f"{get_mode_icon('database')} Switch to Database", id="database_btn")
                yield Button(f"{get_mode_icon('dashboard')} Dashboard", id="dashboard_btn")

    def on_mount(self):
        """Handle screen mount."""
        # If preselect type is set, immediately show creation form
        if self.preselect_type:
            self.show_creation_form(self.preselect_type)

    def on_button_pressed(self, event: Button.Pressed):
        """Handle button presses."""
        if event.button.id.startswith("create_"):
            entity_type = event.button.id.replace("create_", "")
            self.show_creation_form(entity_type)
        elif event.button.id == "database_btn":
            self.action_database_mode()
        elif event.button.id == "dashboard_btn":
            self.action_go_dashboard()
        elif event.button.id == "cultural_rules_btn":
            self.app.notify("Cultural Rules manager - Coming soon!")
        elif event.button.id == "name_gen_btn":
            self.app.notify("Name Generator - Coming soon!")

    def show_creation_form(self, entity_type: str):
        """Show creation form for entity type."""
        from .modals import UniversalEntityModal
        from ..database.schema import Database
        from ..database.models import DatabaseModels

        # Load project database
        db = Database(self.project['database_path'])
        models = DatabaseModels(db.conn)

        # Get cultural rules and locations
        cultural_rules = models.cultural_rules.get_all()
        locations = models.locations.get_all()
        categories = models.categories.get_all()

        self.app.push_screen(
            UniversalEntityModal(entity_type, cultural_rules, locations, categories),
            lambda data: self.on_entity_created(data, entity_type, db)
        )

    def on_entity_created(self, data, entity_type: str, db):
        """Handle entity creation."""
        if data:
            try:
                from ..database.models import DatabaseModels
                models = DatabaseModels(db.conn)

                # Get the appropriate model
                model_map = {
                    'characters': models.characters,
                    'locations': models.locations,
                    'materials': models.materials,
                    'creatures': models.creatures,
                    'factions': models.factions,
                    'concepts': models.concepts,
                    'events': models.events,
                }

                model = model_map.get(entity_type)
                if model:
                    entity_id = model.create(data)
                    self.app.notify(f"{entity_type.title().rstrip('s')} '{data['name']}' created!")

                    # Switch to database mode to view the created entity
                    self.app.push_screen(DatabaseModeScreen(
                        self.project,
                        self.project_manager,
                        preselect_type=entity_type,
                        preselect_id=entity_id
                    ))
                else:
                    self.app.notify(f"Unknown entity type: {entity_type}", severity="error")

            except Exception as e:
                self.app.notify(f"Error creating entity: {str(e)}", severity="error")
            finally:
                db.close()

    def action_database_mode(self):
        """Switch to database mode."""
        self.dismiss()
        self.app.push_screen(DatabaseModeScreen(self.project, self.project_manager))

    def action_go_dashboard(self):
        """Return to dashboard."""
        self.dismiss()

    def action_go_back(self):
        """Go back."""
        self.dismiss()


class DatabaseModeScreen(Screen):
    """Database mode - browsing interface."""

    BINDINGS = [
        Binding("ctrl+1", "worldbuilding_mode", "Worldbuilding"),
        Binding("ctrl+h", "go_dashboard", "Dashboard"),
        Binding("escape", "go_back", "Back"),
    ]

    CSS = """
    DatabaseModeScreen {
        background: $surface;
    }

    #database_container {
        width: 100%;
        height: 100%;
        padding: 2;
    }

    .header {
        text-align: center;
        color: $accent;
        text-style: bold;
        margin-bottom: 2;
    }

    .entity-grid {
        grid-size: 4;
        grid-gutter: 1;
        margin: 2 0;
    }

    .browse-card {
        border: solid $primary-background;
        padding: 2;
        height: 6;
        content-align: center middle;
    }

    .browse-card:hover {
        border: solid $accent;
        background: $primary-background;
    }

    .entity-icon {
        text-align: center;
        font-size: 2;
    }

    .entity-label {
        text-align: center;
        text-style: bold;
    }

    .entity-count {
        text-align: center;
        color: $text-muted;
    }
    """

    def __init__(self, project: Dict, project_manager, preselect_type: str = None, preselect_id: int = None):
        super().__init__()
        self.project = project
        self.project_manager = project_manager
        self.preselect_type = preselect_type
        self.preselect_id = preselect_id

    def compose(self) -> ComposeResult:
        """Compose database mode."""
        with ScrollableContainer(id="database_container"):
            yield Static(
                f"🔨 {self.project['name']} › {get_mode_icon('database')} DATABASE",
                classes="header"
            )
            yield Static("BROWSE YOUR WORLD", classes="header")

            # Search
            yield Input(placeholder=f"{get_action_icon('search')} Search everything...", id="search_input")

            # Entity type grid
            stats = self.project_manager.get_project_stats(self.project['database_path'])

            entity_types = [
                'characters', 'locations', 'materials', 'creatures',
                'factions', 'concepts', 'events'
            ]

            # Use context manager to properly mount children
            with Grid(classes="entity-grid"):
                for entity_type in entity_types:
                    icon = get_entity_icon(entity_type)
                    count = stats.get(entity_type, 0)
                    yield Button(
                        f"{icon}\n({count})\n{entity_type.upper()}",
                        id=f"browse_{entity_type}",
                        classes="browse-card"
                    )

            # Tools
            yield Static("")
            with Horizontal():
                yield Button(f"{get_mode_icon('worldbuilding')} Switch to Worldbuilding", id="worldbuilding_btn")
                yield Button(f"{get_mode_icon('dashboard')} Dashboard", id="dashboard_btn")

    def on_mount(self):
        """Handle screen mount."""
        # If preselect type is set, immediately show that entity list
        if self.preselect_type:
            self.show_entity_list(self.preselect_type)

    def on_button_pressed(self, event: Button.Pressed):
        """Handle button presses."""
        if event.button.id.startswith("browse_"):
            entity_type = event.button.id.replace("browse_", "")
            self.show_entity_list(entity_type)
        elif event.button.id == "worldbuilding_btn":
            self.action_worldbuilding_mode()
        elif event.button.id == "dashboard_btn":
            self.action_go_dashboard()

    def show_entity_list(self, entity_type: str):
        """Show entity list view."""
        # Import here to avoid circular dependencies
        from ..database.schema import Database
        from ..database.models import DatabaseModels

        # Load project database
        db = Database(self.project['database_path'])
        models = DatabaseModels(db.conn)

        self.app.push_screen(EntityListViewScreen(
            self.project,
            self.project_manager,
            entity_type,
            db,
            models,
            preselect_id=self.preselect_id if self.preselect_type == entity_type else None
        ))

    def action_worldbuilding_mode(self):
        """Switch to worldbuilding mode."""
        self.dismiss()
        self.app.push_screen(WorldbuildingModeScreen(self.project, self.project_manager))

    def action_go_dashboard(self):
        """Return to dashboard."""
        self.dismiss()

    def action_go_back(self):
        """Go back."""
        self.dismiss()


class EntityListViewScreen(Screen):
    """Entity list view with details panel."""

    CSS = """
    EntityListViewScreen {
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

    .header {
        color: $accent;
        text-style: bold;
        margin-bottom: 1;
    }

    ListView {
        height: 30;
        border: solid $primary-background;
        margin: 1 0;
    }

    Button {
        margin: 0 1;
    }
    """

    def __init__(self, project: Dict, project_manager, entity_type: str, db, models, preselect_id: int = None):
        super().__init__()
        self.project = project
        self.project_manager = project_manager
        self.entity_type = entity_type
        self.db = db
        self.models = models
        self.preselect_id = preselect_id
        self.selected_entity_id = None

    def compose(self) -> ComposeResult:
        """Compose entity list view."""
        with Horizontal(id="main_container"):
            # Left panel - list
            with Vertical(id="left_panel"):
                icon = get_entity_icon(self.entity_type)
                yield Static(f"{icon} {self.entity_type.upper()}", classes="header")
                yield ListView(id="entity_list")
                with Horizontal():
                    yield Button(f"{get_action_icon('create')} New", id="new_btn", variant="primary")
                    yield Button(f"{get_action_icon('delete')} Delete", id="delete_btn", variant="error")

            # Right panel - details
            with Vertical(id="right_panel"):
                yield ScrollableContainer(
                    Static("Select an entity to view details", id="detail_content"),
                    id="detail_scroll"
                )
                with Horizontal():
                    yield Button(f"{get_action_icon('edit')} Edit", id="edit_btn")
                    yield Button("Back", id="back_btn")

    def on_mount(self):
        """Load entities when mounted."""
        self.load_entities()

    def load_entities(self):
        """Load and display entities."""
        model_map = {
            'characters': self.models.characters,
            'locations': self.models.locations,
            'materials': self.models.materials,
            'creatures': self.models.creatures,
            'factions': self.models.factions,
            'concepts': self.models.concepts,
            'events': self.models.events,
        }

        model = model_map.get(self.entity_type)
        if not model:
            return

        entities = model.get_all()
        list_view = self.query_one("#entity_list", ListView)
        list_view.clear()

        for entity in entities:
            status = entity.get('status', 'draft')
            status_icon = get_status_icon(status)
            name = entity.get('name', 'Unnamed')

            item = ListItem(Label(f"{status_icon} {name}"))
            item.entity_id = entity.get('id')
            list_view.append(item)

        # Auto-select if preselect_id is set
        if self.preselect_id:
            for child in list_view.children:
                if hasattr(child, 'entity_id') and child.entity_id == self.preselect_id:
                    list_view.index = list_view.children.index(child)
                    self.show_entity_details(self.preselect_id)
                    break

    def on_list_view_selected(self, event: ListView.Selected):
        """Handle entity selection."""
        if hasattr(event.item, 'entity_id'):
            self.selected_entity_id = event.item.entity_id
            self.show_entity_details(self.selected_entity_id)

    def show_entity_details(self, entity_id: int):
        """Show entity details."""
        model_map = {
            'characters': self.models.characters,
            'locations': self.models.locations,
            'materials': self.models.materials,
            'creatures': self.models.creatures,
            'factions': self.models.factions,
            'concepts': self.models.concepts,
            'events': self.models.events,
        }

        model = model_map.get(self.entity_type)
        if not model:
            return

        entity = model.get(entity_id)
        if not entity:
            return

        # Build detail view
        detail_scroll = self.query_one("#detail_scroll", ScrollableContainer)
        detail_scroll.remove_children()

        container = Vertical()
        container.mount(Static(entity.get('name', 'Unnamed'), style="bold cyan"))
        container.mount(Static(f"Status: {entity.get('status', 'draft')}"))
        container.mount(Static(""))

        # Show different fields based on entity type
        if self.entity_type == 'characters':
            if entity.get('peak_level'):
                container.mount(Static(f"Peak Level: {entity['peak_level']}"))
            if entity.get('soul_core_level'):
                container.mount(Static(f"Soul Core: {entity['soul_core_level']}"))

        # Common fields
        if entity.get('tags'):
            container.mount(Static(f"Tags: {entity['tags']}"))
        if entity.get('description'):
            container.mount(Static(""))
            container.mount(Static("Description:", style="bold"))
            container.mount(Static(entity['description']))
        if entity.get('notes'):
            container.mount(Static(""))
            container.mount(Static("Notes:", style="bold"))
            container.mount(Static(entity['notes']))

        detail_scroll.mount(container)

    def on_button_pressed(self, event: Button.Pressed):
        """Handle button presses."""
        if event.button.id == "new_btn":
            self.dismiss()
            # Go back to worldbuilding mode with this entity type preselected
            self.app.push_screen(WorldbuildingModeScreen(
                self.project,
                self.project_manager,
                preselect_type=self.entity_type
            ))
        elif event.button.id == "delete_btn":
            if self.selected_entity_id:
                self.app.notify("Delete functionality - Coming soon!")
        elif event.button.id == "edit_btn":
            if self.selected_entity_id:
                self.app.notify("Edit functionality - Coming soon!")
        elif event.button.id == "back_btn":
            self.db.close()
            self.dismiss()
