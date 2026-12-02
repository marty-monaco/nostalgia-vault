"""
Convert a generated script into an editable scene manifest.
"""

from __future__ import annotations

import re
from typing import List, Optional

from .models import Scene, VideoProject, new_project_id


_SCENE_HEADING = re.compile(
    r"(?im)^\s*(?:[-*#]+\s*)?Scene\s+(\d+)\b[^\n]*",
)


def _extract_vo_and_visual(body: str) -> tuple[str, str]:
    voiceover_lines = re.findall(
        r"(?im)^\s*[\[]?VO[\]]?\s*[:\-]?\s*(.+?)\s*$",
        body,
    )
    visual_lines = re.findall(
        r"(?im)^\s*[\[]?VISUAL[\]]?\s*[:\-]?\s*(.+?)\s*$",
        body,
    )

    voiceover = " ".join(line.strip() for line in voiceover_lines).strip()
    visual = " ".join(line.strip() for line in visual_lines).strip()

    if not voiceover:
        voiceover = re.sub(
            r"(?im)^\s*[\[]?(?:VISUAL|VO)[\]]?\s*[:\-]?.*$",
            "",
            body,
        ).strip()

    return voiceover, visual


def _scene_blocks(script_text: str) -> List[tuple[str, str]]:
    matches = list(_SCENE_HEADING.finditer(script_text))
    if not matches:
        return [("Scene 1: Complete Script", script_text.strip())]

    blocks: List[tuple[str, str]] = []
    for index, match in enumerate(matches):
        start = match.start()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(script_text)
        heading = match.group(0).strip(" -*#")
        body = script_text[match.end():end].strip()
        blocks.append((heading or f"Scene {index + 1}", body))
    return blocks


def build_video_project_from_script(
    topic: str,
    script_text: str,
    target_duration_seconds: int = 90,
    project_id: Optional[str] = None,
) -> VideoProject:
    if target_duration_seconds <= 0:
        raise ValueError("Target duration must be positive.")
    if not script_text or not script_text.strip():
        raise ValueError("A non-empty script is required.")

    blocks = _scene_blocks(script_text)
    spoken_lengths = []
    for _, body in blocks:
        voiceover, _ = _extract_vo_and_visual(body)
        spoken_lengths.append(max(1, len(voiceover.split())))

    total_spoken_words = sum(spoken_lengths)
    scene_count = len(blocks)
    scenes: List[Scene] = []

    cursor = 0.0
    for index, ((heading, body), word_count) in enumerate(
        zip(blocks, spoken_lengths),
        start=1,
    ):
        if index == scene_count:
            duration = target_duration_seconds - cursor
        else:
            duration = target_duration_seconds * word_count / total_spoken_words
            duration = round(duration, 2)
            duration = max(duration, 1.0)

        end = round(cursor + duration, 2)

        if index == scene_count:
            end = float(target_duration_seconds)
            duration = round(end - cursor, 2)

        voiceover, visual = _extract_vo_and_visual(body)
        scenes.append(
            Scene(
                scene_index=index,
                title=heading,
                start_time=round(cursor, 2),
                end_time=end,
                duration_seconds=duration,
                voiceover=voiceover,
                visual_prompt=visual,
                asset_prompt=visual,
                caption=voiceover,
            )
        )
        cursor = end

    return VideoProject(
        project_id=project_id or new_project_id(),
        topic=topic.strip() or "Untitled video",
        source_text=script_text,
        target_duration_seconds=target_duration_seconds,
        scenes=scenes,
    )
