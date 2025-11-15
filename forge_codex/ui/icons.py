"""
Icon system for Forge Codex.
Centralized emoji icons for visual categorization.
"""

# Entity type icons
ENTITY_ICONS = {
    'characters': '👤',
    'locations': '📍',
    'materials': '💎',
    'creatures': '🐉',
    'artifacts': '⚔️',
    'factions': '🏛️',
    'concepts': '📜',
    'plants': '🌿',
    'events': '📅',
    'deities': '🎭',
    'categories': '⚡',
    'boons': '✨',
    'cultural_rules': '🌍',
}

# Mode icons
MODE_ICONS = {
    'worldbuilding': '🎨',
    'database': '📊',
    'dashboard': '🏠',
}

# Action icons
ACTION_ICONS = {
    'create': '➕',
    'edit': '✏️',
    'delete': '🗑️',
    'save': '💾',
    'cancel': '❌',
    'search': '🔍',
    'filter': '🔽',
    'settings': '⚙️',
    'help': '❓',
    'generate': '🎲',
    'export': '📤',
    'relationship': '🔗',
}

# Status indicators
STATUS_ICONS = {
    'draft': '○',
    'in-progress': '◐',
    'complete': '●',
}


def get_entity_icon(entity_type: str) -> str:
    """Get icon for entity type."""
    return ENTITY_ICONS.get(entity_type, '📦')


def get_mode_icon(mode: str) -> str:
    """Get icon for mode."""
    return MODE_ICONS.get(mode, '📋')


def get_action_icon(action: str) -> str:
    """Get icon for action."""
    return ACTION_ICONS.get(action, '▪')


def get_status_icon(status: str) -> str:
    """Get icon for status."""
    return STATUS_ICONS.get(status, '○')
