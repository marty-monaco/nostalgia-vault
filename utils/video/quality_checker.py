"""
Validate a video project before it is accepted as a production-ready pilot.
"""

from __future__ import annotations

from typing import Dict, List

from .models import QualityReport, VideoProject


def validate_video_project(project: VideoProject) -> QualityReport:
    checks: Dict[str, bool] = {}
    warnings: List[str] = []
    errors: List[str] = []

    checks["has_scenes"] = bool(project.scenes)
    checks["scene_timing_is_valid"] = project.scene_duration_is_valid()
    checks["has_asset_plan"] = bool(project.asset_specs)
    checks["all_scenes_have_voiceover"] = bool(project.scenes) and all(
        scene.voiceover.strip() for scene in project.scenes
    )
    checks["character_ids_exist"] = all(
        project.character_by_id(character_id) is not None
        for scene in project.scenes
        for character_id in scene.character_ids
    )
    checks["approved_characters_have_references"] = all(
        not character.approved
        or bool(character.reference_image_paths)
        for character in project.characters
    )
    checks["has_narration_cues"] = bool(project.narration_cues)
    checks["has_voiceover_audio"] = bool(project.voiceover_path)
    checks["has_rendered_video"] = bool(project.render_path)

    if not checks["has_scenes"]:
        errors.append("Project has no scenes.")
    if not checks["scene_timing_is_valid"]:
        errors.append("Scene timing is not contiguous or does not equal the target duration.")
    if not checks["all_scenes_have_voiceover"]:
        errors.append("One or more scenes have no voiceover.")
    if not checks["character_ids_exist"]:
        errors.append("One or more scenes reference an unknown character.")
    if not checks["approved_characters_have_references"]:
        errors.append("An approved character has no reference images.")
    if not checks["has_asset_plan"]:
        warnings.append("No visual asset plan was generated.")
    if not checks["has_narration_cues"]:
        warnings.append("Narration timing cues have not been generated.")
    if not checks["has_voiceover_audio"]:
        warnings.append("No real voiceover audio exists.")
    if not checks["has_rendered_video"]:
        warnings.append("No playable rendered video exists.")

    passed = not errors and checks["has_voiceover_audio"] and checks["has_rendered_video"]
    return QualityReport(
        project_id=project.project_id,
        passed=passed,
        checks=checks,
        warnings=warnings,
        errors=errors,
    )
