"""
Typed models for The Vault video-production pipeline.
"""

from __future__ import annotations

import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional


class AssetSource(str, Enum):
    MOCK = "mock"
    STOCK = "stock"
    GENERATED = "generated"
    UPLOADED = "uploaded"


class RenderStatus(str, Enum):
    PENDING = "pending"
    RENDERING = "rendering"
    COMPLETED = "completed"
    FAILED = "failed"
    MOCKED = "mocked"


class VideoJobState(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    PARTIAL = "partial"


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def new_project_id() -> str:
    return f"video-{uuid.uuid4().hex[:12]}"


@dataclass
class CharacterProfile:
    character_id: str
    name: str
    age_range: str = ""
    visual_description: str = ""
    wardrobe: str = ""
    palette: List[str] = field(default_factory=list)
    distinguishing_features: List[str] = field(default_factory=list)
    reference_image_paths: List[str] = field(default_factory=list)
    negative_description: str = ""
    approved: bool = False
    voice_description: str = ""

    def identity_block(self) -> str:
        parts = [
            f"Character: {self.name}",
            f"Visual identity: {self.visual_description}",
            f"Age range: {self.age_range}" if self.age_range else "",
            f"Wardrobe: {self.wardrobe}" if self.wardrobe else "",
            f"Palette: {', '.join(self.palette)}" if self.palette else "",
            (
                f"Distinguishing features: {', '.join(self.distinguishing_features)}"
                if self.distinguishing_features
                else ""
            ),
        ]
        return ". ".join(part.strip().rstrip(".") for part in parts if part.strip()) + "."

    def negative_block(self) -> str:
        return self.negative_description.strip()

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class NarrationCue:
    start_time: float
    end_time: float
    text: str
    speaker: str = "narrator"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class Scene:
    scene_index: int
    title: str
    start_time: float
    end_time: float
    duration_seconds: float
    visual_prompt: str
    voiceover: str
    character_ids: List[str] = field(default_factory=list)
    shot_description: str = ""
    action: str = ""
    on_screen_text: str = ""
    caption: str = ""
    asset_prompt: str = ""
    reference_image: Optional[str] = None
    reference_image_paths: List[str] = field(default_factory=list)
    approved: bool = False
    generated_asset_path: Optional[str] = None
    provider_metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class AssetSpec:
    scene_index: int
    asset_type: str
    source: AssetSource
    prompt: str
    local_path: Optional[str] = None
    caption: str = ""
    status: str = "planned"
    character_ids: List[str] = field(default_factory=list)
    provider_metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        result = asdict(self)
        result["source"] = self.source.value
        return result


@dataclass
class VideoProject:
    project_id: str
    topic: str
    source_text: str
    target_duration_seconds: int = 90
    aspect_ratio: str = "9:16"
    resolution: str = "1080x1920"
    scenes: List[Scene] = field(default_factory=list)
    characters: List[CharacterProfile] = field(default_factory=list)
    narration_cues: List[NarrationCue] = field(default_factory=list)
    asset_specs: List[AssetSpec] = field(default_factory=list)
    voiceover_path: Optional[str] = None
    subtitles_path: Optional[str] = None
    render_path: Optional[str] = None
    visual_style: str = "clean educational 2D animation"
    created_at: datetime = field(default_factory=utc_now)
    updated_at: datetime = field(default_factory=utc_now)

    def character_by_id(self, character_id: str) -> Optional[CharacterProfile]:
        return next(
            (
                character
                for character in self.characters
                if character.character_id == character_id
            ),
            None,
        )

    def total_scene_duration(self) -> float:
        return sum(scene.duration_seconds for scene in self.scenes)

    def scene_duration_is_valid(self, tolerance: float = 0.05) -> bool:
        if not self.scenes:
            return False
        if abs(self.total_scene_duration() - self.target_duration_seconds) > tolerance:
            return False
        cursor = 0.0
        for scene in self.scenes:
            if abs(scene.start_time - cursor) > tolerance:
                return False
            if abs(scene.end_time - scene.start_time - scene.duration_seconds) > tolerance:
                return False
            cursor = scene.end_time
        return abs(cursor - self.target_duration_seconds) <= tolerance

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_id": self.project_id,
            "topic": self.topic,
            "source_text": self.source_text,
            "target_duration_seconds": self.target_duration_seconds,
            "aspect_ratio": self.aspect_ratio,
            "resolution": self.resolution,
            "visual_style": self.visual_style,
            "scenes": [scene.to_dict() for scene in self.scenes],
            "characters": [character.to_dict() for character in self.characters],
            "narration_cues": [cue.to_dict() for cue in self.narration_cues],
            "asset_specs": [asset.to_dict() for asset in self.asset_specs],
            "voiceover_path": self.voiceover_path,
            "subtitles_path": self.subtitles_path,
            "render_path": self.render_path,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


@dataclass
class RenderResult:
    render_path: Optional[str]
    status: RenderStatus
    duration_seconds: float
    resolution: str
    aspect_ratio: str
    warnings: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "render_path": self.render_path,
            "status": self.status.value,
            "duration_seconds": self.duration_seconds,
            "resolution": self.resolution,
            "aspect_ratio": self.aspect_ratio,
            "warnings": self.warnings,
            "metadata": self.metadata,
        }


@dataclass
class QualityReport:
    project_id: str
    passed: bool
    checks: Dict[str, bool]
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class VideoJobStatus:
    job_id: str
    project_id: str
    state: VideoJobState
    progress_pct: int = 0
    message: str = ""
    artifact_path: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "job_id": self.job_id,
            "project_id": self.project_id,
            "state": self.state.value,
            "progress_pct": self.progress_pct,
            "message": self.message,
            "artifact_path": self.artifact_path,
        }
