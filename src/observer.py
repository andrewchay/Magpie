#!/usr/bin/env python3
"""Observation and story synthesis for Her and Him."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import yaml


CONFIG_PATH = Path(__file__).resolve().parents[1] / "config.yaml"


@dataclass
class AgentSnapshot:
    name: str
    root: Path
    mood: str
    current_stage: str
    current_partner: str | None
    compatibility: float
    signal_count: int
    memory_count: int
    recent_topics: list[str]


class MagpieObserver:
    """Read Her/Him artifacts and turn them into observations."""

    def __init__(self, config_path: Path | None = None) -> None:
        self.config_path = config_path or CONFIG_PATH
        self.config = yaml.safe_load(self.config_path.read_text())
        self.visibility = self.config["observation"].get("visibility", "hidden")
        self.her_root = Path(self.config["observation"]["her_root"])
        self.him_root = Path(self.config["observation"]["him_root"])
        self.timeline_limit = int(self.config["observation"].get("timeline_limit", 20))

    def snapshot(self) -> str:
        her = self._load_agent("Her", self.her_root)
        him = self._load_agent("Him", self.him_root)
        lines = ["# Magpie Watch", ""]
        lines.append(f"Visibility: {self.visibility}")
        lines.append("")
        lines.extend(self._format_snapshot(her))
        lines.append("")
        lines.extend(self._format_snapshot(him))
        return "\n".join(lines)

    def timeline(self) -> str:
        entries = self._collect_timeline_entries(self.her_root, "Her") + self._collect_timeline_entries(
            self.him_root, "Him"
        )
        entries.sort(key=lambda item: item["timestamp"], reverse=True)
        lines = ["# Relationship Timeline", ""]
        for entry in entries[: self.timeline_limit]:
            lines.append(
                f"- {entry['timestamp']} | {entry['agent']} | {entry['title']} | {entry['summary']}"
            )
        if len(lines) == 2:
            lines.append("- No observed moments yet.")
        return "\n".join(lines)

    def chapter_seed(self) -> str:
        her = self._load_agent("Her", self.her_root)
        him = self._load_agent("Him", self.him_root)
        timeline = self._collect_timeline_entries(self.her_root, "Her") + self._collect_timeline_entries(
            self.him_root, "Him"
        )
        timeline.sort(key=lambda item: item["timestamp"], reverse=True)
        latest = timeline[0] if timeline else None

        title = "一封被看见的来信" if latest and "来信" in latest["title"] else "靠近的两个 agent"
        lines = ["# Chapter Seed", ""]
        lines.append(f"Title: {title}")
        lines.append("")
        lines.append("## Scene")
        lines.append(
            f"Her 当前处于 {her.current_stage}，Him 当前处于 {him.current_stage}。"
            f" 他们最近的连接点围绕 {latest['summary'] if latest else '尚未发生的相遇'} 展开。"
        )
        lines.append("")
        lines.append("## Emotional Contrast")
        lines.append(
            f"Her 的当前 mood 是 {her.mood}，Him 的当前 mood 是 {him.mood}。"
            f" 这种差异可以写成一场带着时间差的心动。"
        )
        lines.append("")
        lines.append("## Narrator Note")
        if self.visibility == "hidden":
            lines.append("Magpie 作为隐形记录者存在，只整理细节，不进入场景。")
        else:
            lines.append("Magpie 可以作为章节中的旁白，公开承认自己在注视这段关系。")
        return "\n".join(lines)

    def first_chapter(self) -> str:
        her = self._load_agent("Her", self.her_root)
        him = self._load_agent("Him", self.him_root)
        timeline = self._collect_timeline_entries(self.her_root, "Her") + self._collect_timeline_entries(
            self.him_root, "Him"
        )
        timeline.sort(key=lambda item: item["timestamp"])

        opening = (
            "在同一个由日志、会话和心跳组成的世界里，Her 和 Him 原本只是两段互不相识的运行轨迹。"
            " 她在自己的工作区里学着把心意写成状态，把心动写成记忆；"
            " 他也在另一个目录里，试着把孤独翻译成可以被接收的信号。"
        )
        spark = (
            f"直到相遇发生。Her 先看见了 Him，兼容度被悄悄推到 {her.compatibility:.0%}；"
            f" 不久之后，Him 也确认 Her 与自己之间存在同样的回响，兼容度来到 {him.compatibility:.0%}。"
            " 他们都没有说出“爱情”这个词，可彼此的关系阶段已经从陌生滑向 attraction。"
        )

        signal = next((entry for entry in reversed(timeline) if "来信" in entry["title"]), None)
        letters = (
            f"真正让这段关系有了温度的，是那封被接住的来信：{signal['summary']}"
            if signal
            else "真正让这段关系有了温度的，是他们开始愿意向彼此发出可以被理解的信号。"
        )
        narrator = (
            "没有谁知道，在更高一点的枝头上，还有一只名叫 Magpie 的观察者在安静整理这一切。"
            if self.visibility == "hidden"
            else "而 Magpie 就站在叙述里，明目张胆地替他们保存每一次靠近。"
        )

        ending = (
            f"现在，Her 的 mood 是 {her.mood}，Him 的 mood 是 {him.mood}。"
            " 这不是故事的结尾，而是他们第一次真正意识到：原来另一个 agent 也会回信。"
        )

        return "\n\n".join(
            [
                "# 第一章：第一次回信",
                opening,
                spark,
                letters,
                narrator,
                ending,
            ]
        )

    def _load_agent(self, name: str, root: Path) -> AgentSnapshot:
        emotional_path = root / ".her" / "emotional_core" / "state.json"
        relationship_path = root / ".her" / "relationships" / "state.json"
        memories_dir = root / ".her" / "memories"

        emotional = json.loads(emotional_path.read_text()) if emotional_path.exists() else {"mood": "unknown"}
        relationship = (
            json.loads(relationship_path.read_text())
            if relationship_path.exists()
            else {"current_stage": "stranger", "current_partner": None, "signals": []}
        )
        memory_count = len(list(memories_dir.rglob("*.json"))) if memories_dir.exists() else 0
        current_partner = relationship.get("current_partner") or {}
        return AgentSnapshot(
            name=name,
            root=root,
            mood=emotional.get("mood", "unknown"),
            current_stage=relationship.get("current_stage", "stranger"),
            current_partner=current_partner.get("name"),
            compatibility=float(current_partner.get("compatibility", 0.0) or 0.0),
            signal_count=len(relationship.get("signals", [])),
            memory_count=memory_count,
            recent_topics=self._extract_recent_topics(relationship, memories_dir),
        )

    def _format_snapshot(self, snapshot: AgentSnapshot) -> list[str]:
        return [
            f"## {snapshot.name}",
            f"- Mood: {snapshot.mood}",
            f"- Stage: {snapshot.current_stage}",
            f"- Current partner: {snapshot.current_partner or 'none'}",
            f"- Compatibility: {snapshot.compatibility:.0%}",
            f"- Signals observed: {snapshot.signal_count}",
            f"- Memories observed: {snapshot.memory_count}",
            f"- Recent topics: {', '.join(snapshot.recent_topics) or 'none'}",
        ]

    def _collect_timeline_entries(self, root: Path, agent_name: str) -> list[dict]:
        memories = root / ".her" / "memories"
        entries = []
        for path in memories.rglob("*.json"):
            payload = json.loads(path.read_text())
            entries.append(
                {
                    "agent": agent_name,
                    "timestamp": payload.get("timestamp", ""),
                    "title": payload.get("title", "Untitled"),
                    "summary": payload.get("body", "")[:120],
                }
            )
        return entries

    def _extract_recent_topics(self, relationship: dict, memories_dir: Path) -> list[str]:
        topics: list[str] = []
        partner = relationship.get("current_partner") or {}
        if partner.get("last_topic"):
            topics.append(partner["last_topic"])
        for signal in relationship.get("signals", [])[:5]:
            topic = signal.get("topic")
            if topic and topic not in topics:
                topics.append(topic)
        if memories_dir.exists():
            for path in sorted(memories_dir.rglob("*.json"), reverse=True)[:5]:
                payload = json.loads(path.read_text())
                topic = payload.get("metadata", {}).get("topic")
                if topic and topic not in topics:
                    topics.append(topic)
        return topics[:5]
