"""
Create scene asset specifications with character continuity metadata.
"""

from __future__ import annotations

from typing import List

from .character_continuity import build_scene_prompt
from .models import AssetSpec, AssetSource, VideoProject


def plan_visual_assets(project: VideoProject) -> List[AssetSpec]:
    assets: List[AssetSpec] = []

    for scene in project.scenes:
        prompt = build_scene_prompt(project, scene)
        scene.asset_prompt = prompt
        scene.reference_image_paths = [
            reference
            for character_id in scene.character_ids
            if (character := project.character_by_id(character_id))
            for reference in character.reference_image_paths
            if reference
        ]

        assets.append(
            AssetSpec(
                scene_index=scene.scene_index,
                asset_type="background_visual",
                source=AssetSource.MOCK,
                prompt=prompt,
                caption=scene.on_screen_text,
                status="planned",
                character_ids=list(scene.character_ids),
                provider_metadata={
                    "reference_images": scene.reference_image_paths,
                    "aspect_ratio": project.aspect_ratio,
                    "resolution": project.resolution,
                },
            )
        )

    project.asset_specs = assets
    project.updated_at = __import__(
        "datetime"
    ).datetime.now(__import__("datetime").timezone.utc)
    return assets
