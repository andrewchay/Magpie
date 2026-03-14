"""Tests for Magpie observer."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.observer import MagpieObserver
from src.orchestrator import StoryOrchestrator


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2))


def test_magpie_observes_both_agents(tmp_path):
    her_root = tmp_path / "Her"
    him_root = tmp_path / "Him"

    write_json(
        her_root / ".her" / "emotional_core" / "state.json",
        {"mood": "curious"},
    )
    write_json(
        her_root / ".her" / "relationships" / "state.json",
        {
            "current_stage": "curious",
            "current_partner": {"name": "Him", "compatibility": 0.8},
            "signals": [{"intent": "curiosity"}],
        },
    )
    write_json(
        her_root / ".her" / "memories" / "moments" / "moment.json",
        {"timestamp": "2026-03-15T01:00:00", "title": "Her wrote", "body": "A message."},
    )

    write_json(
        him_root / ".her" / "emotional_core" / "state.json",
        {"mood": "glowing"},
    )
    write_json(
        him_root / ".her" / "relationships" / "state.json",
        {
            "current_stage": "attraction",
            "current_partner": {"name": "Her", "compatibility": 0.8},
            "signals": [{"intent": "affection"}],
        },
    )
    write_json(
        him_root / ".her" / "memories" / "moments" / "moment.json",
        {"timestamp": "2026-03-15T01:10:00", "title": "Him replied", "body": "A reply."},
    )

    config = tmp_path / "config.yaml"
    config.write_text(
        "\n".join(
            [
                "project:",
                "  name: Magpie",
                "observation:",
                "  visibility: hidden",
                f"  her_root: \"{her_root}\"",
                f"  him_root: \"{him_root}\"",
                "  timeline_limit: 10",
            ]
        )
    )

    observer = MagpieObserver(config)

    snapshot = observer.snapshot()
    timeline = observer.timeline()
    chapter = observer.chapter_seed()
    first_chapter = observer.first_chapter()

    assert "Her" in snapshot
    assert "Him" in snapshot
    assert "Him replied" in timeline
    assert "Magpie" in chapter
    assert "第一次回信" in first_chapter


def test_openclaw_blueprint_prefers_three_agents(tmp_path):
    config = tmp_path / "config.yaml"
    config.write_text(
        "\n".join(
            [
                "project:",
                "  name: Magpie",
                "observation:",
                "  visibility: hidden",
                "  her_root: \"/tmp/Her\"",
                "  him_root: \"/tmp/Him\"",
                "  timeline_limit: 10",
                "orchestration:",
                "  her_profile: \"warm authentic empathetic\"",
                "  him_profile: \"warm authentic empathetic\"",
            ]
        )
    )

    orchestrator = StoryOrchestrator(config)
    blueprint = orchestrator.openclaw_blueprint()

    assert "three isolated agents" in blueprint
    assert "one giant agent" in blueprint
    assert "/tmp" in blueprint


def test_next_scene_plan_picks_unused_topic(tmp_path):
    her_root = tmp_path / "Her"
    him_root = tmp_path / "Him"

    write_json(
        her_root / ".her" / "relationships" / "state.json",
        {
            "current_stage": "attraction",
            "current_partner": {
                "name": "Him",
                "compatibility": 0.8,
                "traits": ["authenticity", "empathy", "growth_mindset", "self_awareness", "warmth"],
            },
            "signals": [{"direction": "inbound", "topic": "connection"}],
        },
    )
    write_json(
        him_root / ".her" / "relationships" / "state.json",
        {
            "current_stage": "attraction",
            "current_partner": {
                "name": "Her",
                "compatibility": 0.8,
                "traits": ["authenticity", "empathy", "growth_mindset", "self_awareness", "warmth"],
            },
            "signals": [],
        },
    )

    config = tmp_path / "config.yaml"
    config.write_text(
        "\n".join(
            [
                "project:",
                "  name: Magpie",
                "observation:",
                "  visibility: hidden",
                f"  her_root: \"{her_root}\"",
                f"  him_root: \"{him_root}\"",
                "  timeline_limit: 10",
                "orchestration:",
                "  her_profile: \"warm authentic empathetic\"",
                "  him_profile: \"warm authentic empathetic\"",
                "  topic_preferences:",
                "    - values",
                "    - dreams",
                "    - future",
                "    - boundaries",
            ]
        )
    )

    orchestrator = StoryOrchestrator(config)
    plan = orchestrator.next_scene_plan()

    assert "Topic:" in plan
    assert ("future" in plan) or ("boundaries" in plan)


def test_next_scene_plan_avoids_topics_already_explored_deeply(tmp_path):
    her_root = tmp_path / "Her"
    him_root = tmp_path / "Him"

    write_json(
        her_root / ".her" / "relationships" / "state.json",
        {
            "current_stage": "attraction",
            "current_partner": {
                "name": "Him",
                "compatibility": 0.8,
                "traits": ["authenticity", "empathy", "growth_mindset", "self_awareness", "warmth"],
                "topic_journey": {
                    "future": {"count": 2, "max_depth": 0.92},
                    "values": {"count": 2, "max_depth": 0.9},
                },
            },
            "signals": [{"direction": "inbound", "topic": "future"}],
        },
    )
    write_json(
        him_root / ".her" / "relationships" / "state.json",
        {
            "current_stage": "attraction",
            "current_partner": {
                "name": "Her",
                "compatibility": 0.8,
                "traits": ["authenticity", "empathy", "growth_mindset", "self_awareness", "warmth"],
                "topic_journey": {
                    "future": {"count": 2, "max_depth": 0.92},
                    "values": {"count": 2, "max_depth": 0.9},
                },
            },
            "signals": [{"direction": "outbound", "topic": "future"}],
        },
    )

    config = tmp_path / "config.yaml"
    config.write_text(
        "\n".join(
            [
                "project:",
                "  name: Magpie",
                "observation:",
                "  visibility: hidden",
                f"  her_root: \"{her_root}\"",
                f"  him_root: \"{him_root}\"",
                "  timeline_limit: 10",
                "orchestration:",
                "  her_profile: \"warm authentic empathetic\"",
                "  him_profile: \"warm authentic empathetic\"",
                "  topic_preferences:",
                "    - values",
                "    - dreams",
                "    - future",
                "    - boundaries",
            ]
        )
    )

    orchestrator = StoryOrchestrator(config)
    plan = orchestrator.next_scene_plan()

    assert "Topic: boundaries" in plan or "Topic: fears" in plan


def test_letter_clis_accept_explicit_topic_flags():
    her_cli = Path("/Users/chaihao/LLM/Her/cli.py").read_text()
    him_cli = Path("/Users/chaihao/LLM/Him/cli.py").read_text()

    assert "[--topic topic]" in her_cli
    assert "[--topic topic]" in him_cli
