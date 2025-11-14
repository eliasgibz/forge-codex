"""
Export functionality for Forge Codex entities.
Supports Markdown, HTML, and JSON formats.
"""

import json
from typing import Dict, List, Any
from datetime import datetime


def _normalize_entity_type(entity_type: str) -> str:
    """Convert plural entity type to singular for comparisons."""
    return entity_type.rstrip('s') if entity_type.endswith('s') else entity_type


def export_entity_to_markdown(entity: Dict[str, Any], entity_type: str) -> str:
    """
    Export a single entity to Markdown format.

    Args:
        entity: Entity dictionary
        entity_type: Type of entity (singular or plural)

    Returns:
        Markdown string
    """
    # Normalize entity type to singular for comparisons
    entity_type_normalized = _normalize_entity_type(entity_type)

    md = f"# {entity.get('name', 'Unnamed')}\n\n"
    md += f"**Type**: {entity_type.capitalize()}\n"
    md += f"**Status**: {entity.get('status', 'draft').capitalize()}\n\n"

    # Add entity-specific fields
    if entity_type_normalized == "character":
        if entity.get('peak_level'):
            md += f"**Peak Level**: {entity['peak_level']}\n"
        if entity.get('soul_core_level'):
            md += f"**Soul Core**: {entity['soul_core_level']}\n"

    elif entity_type_normalized == "location":
        if entity.get('location_type'):
            md += f"**Type**: {entity['location_type']}\n"
        if entity.get('region'):
            md += f"**Region**: {entity['region']}\n"
        if entity.get('population'):
            md += f"**Population**: {entity['population']}\n"

    elif entity_type_normalized == "material":
        if entity.get('material_type'):
            md += f"**Type**: {entity['material_type']}\n"
        if entity.get('rarity'):
            md += f"**Rarity**: {entity['rarity'].capitalize()}\n"

    elif entity_type_normalized == "creature":
        if entity.get('creature_type'):
            md += f"**Type**: {entity['creature_type']}\n"
        if entity.get('threat_level'):
            md += f"**Threat Level**: {entity['threat_level']}/10\n"

    elif entity_type_normalized == "faction":
        if entity.get('faction_type'):
            md += f"**Type**: {entity['faction_type']}\n"
        if entity.get('member_count'):
            md += f"**Members**: {entity['member_count']}\n"

    elif entity_type_normalized == "event":
        if entity.get('event_type'):
            md += f"**Type**: {entity['event_type']}\n"
        if entity.get('date'):
            md += f"**Date**: {entity['date']}\n"

    # Tags
    if entity.get('tags'):
        md += f"\n**Tags**: {entity['tags']}\n"

    # Description
    if entity.get('description'):
        md += f"\n## Description\n\n{entity['description']}\n"

    # Notes
    if entity.get('notes'):
        md += f"\n## Notes\n\n{entity['notes']}\n"

    # Metadata
    md += f"\n---\n"
    md += f"*Created*: {entity.get('created_at', 'Unknown')}\n"
    md += f"*Updated*: {entity.get('updated_at', 'Unknown')}\n"

    return md


def export_entities_to_markdown(entities: List[Dict[str, Any]], entity_type: str) -> str:
    """
    Export multiple entities to Markdown format.

    Args:
        entities: List of entity dictionaries
        entity_type: Type of entities

    Returns:
        Markdown string
    """
    md = f"# {entity_type.capitalize()}s Export\n\n"
    md += f"*Exported on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n\n"
    md += f"Total {entity_type}s: {len(entities)}\n\n"
    md += "---\n\n"

    for entity in entities:
        md += export_entity_to_markdown(entity, entity_type)
        md += "\n---\n\n"

    return md


def export_entity_to_html(entity: Dict[str, Any], entity_type: str) -> str:
    """
    Export a single entity to HTML format.

    Args:
        entity: Entity dictionary
        entity_type: Type of entity (singular or plural)

    Returns:
        HTML string
    """
    # Normalize entity type to singular for comparisons
    entity_type_normalized = _normalize_entity_type(entity_type)

    html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>{entity.get('name', 'Unnamed')}</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }}
        h1 {{ color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }}
        h2 {{ color: #34495e; margin-top: 30px; }}
        .meta {{ color: #7f8c8d; font-size: 0.9em; }}
        .tag {{ background: #3498db; color: white; padding: 3px 8px; border-radius: 3px; margin-right: 5px; }}
        .status {{ display: inline-block; padding: 5px 10px; border-radius: 5px; font-weight: bold; }}
        .status-draft {{ background: #f39c12; color: white; }}
        .status-in-progress {{ background: #3498db; color: white; }}
        .status-complete {{ background: #27ae60; color: white; }}
    </style>
</head>
<body>
    <h1>{entity.get('name', 'Unnamed')}</h1>
    <p class="meta">
        <strong>Type:</strong> {entity_type.capitalize()} |
        <strong>Status:</strong> <span class="status status-{entity.get('status', 'draft')}">{entity.get('status', 'draft').capitalize()}</span>
    </p>
"""

    # Add entity-specific fields
    if entity_type_normalized == "character":
        if entity.get('peak_level') or entity.get('soul_core_level'):
            html += "<p>"
            if entity.get('peak_level'):
                html += f"<strong>Peak Level:</strong> {entity['peak_level']} | "
            if entity.get('soul_core_level'):
                html += f"<strong>Soul Core:</strong> {entity['soul_core_level']}"
            html += "</p>"

    # Tags
    if entity.get('tags'):
        html += "<p>"
        for tag in entity['tags'].split(','):
            html += f'<span class="tag">{tag.strip()}</span> '
        html += "</p>"

    # Description
    if entity.get('description'):
        html += f"<h2>Description</h2><p>{entity['description']}</p>"

    # Notes
    if entity.get('notes'):
        html += f"<h2>Notes</h2><p>{entity['notes']}</p>"

    # Metadata
    html += f"""
    <hr>
    <p class="meta">
        <em>Created:</em> {entity.get('created_at', 'Unknown')} |
        <em>Updated:</em> {entity.get('updated_at', 'Unknown')}
    </p>
</body>
</html>
"""
    return html


def export_entities_to_json(entities: List[Dict[str, Any]], entity_type: str) -> str:
    """
    Export entities to JSON format.

    Args:
        entities: List of entity dictionaries
        entity_type: Type of entities

    Returns:
        JSON string
    """
    export_data = {
        "export_date": datetime.now().isoformat(),
        "entity_type": entity_type,
        "count": len(entities),
        "entities": entities
    }
    return json.dumps(export_data, indent=2, default=str)


def export_all_data(db_models) -> str:
    """
    Export all database data to JSON format.

    Args:
        db_models: DatabaseModels instance

    Returns:
        JSON string
    """
    all_data = {
        "export_date": datetime.now().isoformat(),
        "characters": db_models.characters.get_all(),
        "locations": db_models.locations.get_all(),
        "materials": db_models.materials.get_all(),
        "creatures": db_models.creatures.get_all(),
        "factions": db_models.factions.get_all(),
        "concepts": db_models.concepts.get_all(),
        "events": db_models.events.get_all(),
        "categories": db_models.categories.get_all(),
        "boons": db_models.boons.get_all(),
        "cultural_rules": db_models.cultural_rules.get_all(),
    }
    return json.dumps(all_data, indent=2, default=str)
