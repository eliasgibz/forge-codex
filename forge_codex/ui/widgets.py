"""
Custom widgets for Forge Codex TUI.
"""

from textual.widgets import Static, Button, Input, Select, TextArea, Checkbox, Label
from textual.containers import Container, Vertical, Horizontal
from textual.app import ComposeResult
from rich.text import Text


class StatusBadge(Static):
    """A colored badge showing entity status."""

    def __init__(self, status: str, **kwargs):
        super().__init__(**kwargs)
        self.status = status

    def render(self) -> Text:
        """Render the status badge with color."""
        colors = {
            'draft': 'yellow',
            'in-progress': 'blue',
            'complete': 'green'
        }

        color = colors.get(self.status, 'white')
        return Text(f" {self.status.upper()} ", style=f"bold {color} on black")


class EntityListItem(Static):
    """A single item in the entity list."""

    def __init__(self, entity_id: int, name: str, status: str = None, **kwargs):
        super().__init__(**kwargs)
        self.entity_id = entity_id
        self.entity_name = name
        self.entity_status = status

    def render(self) -> Text:
        """Render the list item."""
        # Status indicator
        status_dots = {
            'draft': '○',
            'in-progress': '◐',
            'complete': '●'
        }

        dot = status_dots.get(self.entity_status, '○')

        # Build text
        text = Text()
        text.append(f"{dot} ", style="bold")
        text.append(self.entity_name)

        return text


class FormField(Container):
    """A labeled form field container."""

    def __init__(self, label: str, widget, **kwargs):
        super().__init__(**kwargs)
        self.field_label = label
        self.field_widget = widget

    def compose(self) -> ComposeResult:
        """Compose the form field."""
        yield Label(self.field_label)
        yield self.field_widget
