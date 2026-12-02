"""
Build fixed identity blocks and scene-specific visual prompts.
"""

from __future__ import annotations

from typing import Iterable, Optional

from .models import CharacterProfile, Scene, VideoProject


CONTINUITY_RULES = (
    "Preserve the same established character identity in every shot.",
    "Do not redesign the face, hair, clothing, body proportions, or key accessories.",
    "Only change pose, expression, camera angle, framing, lighting, and visible action "
    "when explicitly requested.",
    "Keep all characters in the same visual style and consistent 9:16 framing.",
)


def build_scene_prompt(
    project: VideoProject,
    scene: Scene,
    character_ids: Optional[Iterable[str]] = None,
) -> str:
    ids = list(character_ids or scene.character_ids)
    identities = []

    for character_id in ids:
        character = project.character_by_id(character_id)
        if character:
            identities.append(character.identity_block())
            if character.negative_block():
                identities.append(f"Exclude: {character.negative_block()}")

    prompt_parts = [
        f"Visual style: {project.visual_style}",
        f"Scene: {scene.title}",
        f"Shot: {scene.shot_description or scene.visual_prompt}",
        f"Action: {scene.action}" if scene.action else "",
        f"On-screen text: {scene.on_screen_text}" if scene.on_screen_text else "",
        "Continuity rules:",
        *CONTINUITY_RULES,
    ]

    if identities:
        prompt_parts.extend(["Fixed character identities:", *identities])

    if scene.reference_image_paths:
        prompt_parts.append(
            "Use the supplied reference image(s) as the visual identity source."
        )

    prompt_parts.append(
        "Educational, clear, safe for school use, no logos or text not explicitly requested."
    )
    return "\n".join(part for part in prompt_parts if part.strip())


def character_manifest(project: VideoProject) -> dict:
    """Serializable character data useful for review and future provider adapters."""
    return {
        "project_id": project.project_id,
        "visual_style": project.visual_style,
        "characters": [character.to_dict() for character in project.characters],
    }
