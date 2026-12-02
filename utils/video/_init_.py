"""
Internal video-production package for The Vault.
"""

from .character_continuity import build_scene_prompt, character_manifest
from .models import (
    AssetSpec,
    CharacterProfile,
    NarrationCue,
    QualityReport,
    RenderResult,
    RenderStatus,
    Scene,
    VideoJobStatus,
    VideoJobState,
    VideoProject,
)
from .script_planner import build_video_project_from_script
from .orchestrator import VideoProductionOrchestrator

__all__ = [
    "AssetSpec",
    "CharacterProfile",
    "NarrationCue",
    "QualityReport",
    "RenderResult",
    "RenderStatus",
    "Scene",
    "VideoJobStatus",
    "VideoJobState",
    "VideoProject",
    "build_scene_prompt",
    "character_manifest",
    "build_video_project_from_script",
    "VideoProductionOrchestrator",
]
