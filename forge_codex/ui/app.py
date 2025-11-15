"""
Main Textual application for Forge Codex.
Multi-project worldbuilding tool with two-mode interface.
"""

from textual.app import App, ComposeResult
from textual.widgets import Header, Footer
from textual.binding import Binding

from ..database.projects import ProjectManager
from .screens import ProjectSelectionScreen


class ForgeCodexApp(App):
    """Main Forge Codex TUI application with multi-project support."""

    BINDINGS = [
        Binding("ctrl+q", "quit", "Quit"),
        Binding("f1", "show_help", "Help"),
    ]

    TITLE = "Forge Codex - Multi-Project Worldbuilding Tool"

    def __init__(self):
        super().__init__()
        self.project_manager = None

    def on_mount(self):
        """Initialize the application and show project selection."""
        try:
            # Initialize project manager
            self.project_manager = ProjectManager()

            # Show project selection screen
            self.push_screen(ProjectSelectionScreen(self.project_manager))

        except Exception as e:
            self.notify(f"Error initializing application: {str(e)}", severity="error")

    def action_show_help(self):
        """Show help information."""
        help_text = """
FORGE CODEX - MULTI-PROJECT WORLDBUILDING TOOL

Two Modes:
  🎨 WORLDBUILDING - Create new entities
  📊 DATABASE - Browse existing entities

Keyboard Shortcuts:
  Ctrl+1 - Worldbuilding Mode
  Ctrl+2 - Database Mode
  Ctrl+H - Dashboard/Projects
  Ctrl+N - New Project/Entity
  Ctrl+Q - Quit
  F1 - Help
  Escape - Go Back

Getting Started:
1. Create a new project
2. Enter Worldbuilding mode to create entities
3. Switch to Database mode to browse
4. Each project has its own database

Entity Types:
  👤 Characters
  📍 Locations
  💎 Materials
  🐉 Creatures
  🏛️ Factions
  📜 Concepts
  📅 Events
        """
        self.notify(help_text, timeout=20)

    def action_quit(self):
        """Quit the application."""
        if self.project_manager:
            self.project_manager.close()
        self.exit()


def run():
    """Run the Forge Codex application."""
    app = ForgeCodexApp()
    app.run()
