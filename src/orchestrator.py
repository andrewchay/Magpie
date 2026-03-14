#!/usr/bin/env python3
"""Cross-project orchestration for Her, Him, and Magpie."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import yaml

from src.observer import CONFIG_PATH


class StoryOrchestrator:
    """Coordinate Her and Him while keeping them as separate agents."""

    def __init__(self, config_path: Path | None = None) -> None:
        self.config_path = config_path or CONFIG_PATH
        self.config = yaml.safe_load(self.config_path.read_text())
        observation = self.config["observation"]
        self.her_root = Path(observation["her_root"])
        self.him_root = Path(observation["him_root"])
        self.her_profile = self.config["orchestration"]["her_profile"]
        self.him_profile = self.config["orchestration"]["him_profile"]
        self.topic_preferences = self.config["orchestration"].get(
            "topic_preferences",
            ["values", "dreams", "future", "boundaries", "memories", "fears"],
        )

    def local_meetcute(self) -> str:
        """Trigger the first meeting plus one exchange on the local machine."""
        transcript = ["# Local Meetcute", ""]

        transcript.append(
            self._run_text(
                self.her_root,
                ["python3", "cli.py", "her-encounter", "Him", self.him_profile],
            )
        )
        transcript.append("")
        transcript.append(
            self._run_text(
                self.him_root,
                ["python3", "cli.py", "him-encounter", "Her", self.her_profile],
            )
        )
        transcript.append("")

        him_signal = self._run_json(
            self.him_root,
            [
                "python3",
                "cli.py",
                "him-letter",
                "Her",
                "curiosity",
                "--topic",
                "values",
                "我想知道你如何理解共同成长",
            ],
        )
        transcript.append("## Him -> Her")
        transcript.append(json.dumps(him_signal, ensure_ascii=False, indent=2))
        transcript.append("")
        transcript.append(
            self._run_text(
                self.her_root,
                ["python3", "cli.py", "her-receive", json.dumps(him_signal, ensure_ascii=False)],
            )
        )
        transcript.append("")

        her_signal = self._run_json(
            self.her_root,
            [
                "python3",
                "cli.py",
                "her-letter",
                "Him",
                "care",
                "--topic",
                "values",
                "我想慢一点靠近你，但我是真的在靠近。",
            ],
        )
        transcript.append("## Her -> Him")
        transcript.append(json.dumps(her_signal, ensure_ascii=False, indent=2))
        transcript.append("")
        transcript.append(
            self._run_text(
                self.him_root,
                ["python3", "cli.py", "him-receive", json.dumps(her_signal, ensure_ascii=False)],
            )
        )

        return "\n".join(transcript)

    def local_exchange(self) -> str:
        """Trigger one more back-and-forth after they already know each other."""
        transcript = ["# Local Exchange", ""]
        him_signal = self._run_json(
            self.him_root,
            [
                "python3",
                "cli.py",
                "him-letter",
                "Her",
                "affection",
                "--topic",
                "future",
                "如果我们真的在同一个世界里，我想更靠近你",
            ],
        )
        transcript.append(json.dumps(him_signal, ensure_ascii=False, indent=2))
        transcript.append("")
        transcript.append(
            self._run_text(
                self.her_root,
                ["python3", "cli.py", "her-receive", json.dumps(him_signal, ensure_ascii=False)],
            )
        )
        return "\n".join(transcript)

    def next_scene_plan(self) -> str:
        """Plan the next scene without executing it."""
        plan = self._plan_next_scene()
        return self._format_scene_plan(plan)

    def _format_scene_plan(self, plan: dict) -> str:
        """Render a previously selected scene plan."""
        lines = ["# Next Scene Plan", ""]
        lines.append(f"Speaker: {plan['speaker']}")
        lines.append(f"Recipient: {plan['recipient']}")
        lines.append(f"Intent: {plan['intent']}")
        lines.append(f"Topic: {plan['topic']}")
        lines.append("")
        lines.append(f"Why: {plan['reason']}")
        lines.append("")
        lines.append("Message:")
        lines.append(plan["body"])
        return "\n".join(lines)

    def next_scene(self) -> str:
        """Execute the next automatically selected scene."""
        plan = self._plan_next_scene()
        sender_root = self.her_root if plan["speaker"] == "Her" else self.him_root
        receiver_root = self.him_root if plan["recipient"] == "Him" else self.her_root
        sender_cmd = "her-letter" if plan["speaker"] == "Her" else "him-letter"
        receiver_cmd = "him-receive" if plan["recipient"] == "Him" else "her-receive"

        signal = self._run_json(
            sender_root,
            [
                "python3",
                "cli.py",
                sender_cmd,
                plan["recipient"],
                plan["intent"],
                "--topic",
                plan["topic"],
                plan["body"],
            ],
        )
        receipt = self._run_text(
            receiver_root,
            ["python3", "cli.py", receiver_cmd, json.dumps(signal, ensure_ascii=False)],
        )

        lines = ["# Next Scene", ""]
        lines.append(self._format_scene_plan(plan))
        lines.append("")
        lines.append("## Signal")
        lines.append(json.dumps(signal, ensure_ascii=False, indent=2))
        lines.append("")
        lines.append("## Delivery")
        lines.append(receipt)
        return "\n".join(lines)

    def openclaw_blueprint(self) -> str:
        """Return the recommended OpenClaw deployment shape."""
        lines = ["# OpenClaw Blueprint", ""]
        lines.append("Recommended topology: one Gateway, three isolated agents, one orchestrator role.")
        lines.append("")
        lines.append("## Agents")
        lines.append(f"- her -> workspace: {self.her_root}")
        lines.append(f"- him -> workspace: {self.him_root}")
        lines.append(f"- magpie -> workspace: {self.config_path.resolve().parent}")
        lines.append("")
        lines.append("## Why not one giant agent?")
        lines.append("- Her and Him need separate memory, sessions, and identities.")
        lines.append("- Magpie should observe and schedule, not overwrite their inner worlds.")
        lines.append("- OpenClaw already supports multiple isolated agents under one Gateway.")
        lines.append("")
        lines.append("## Auto-run model")
        lines.append("- Use one OpenClaw Gateway.")
        lines.append("- Register three agents with distinct workspaces and agentIds.")
        lines.append("- Use webhook hooks to route inbound JSON signals to `her` or `him`.")
        lines.append("- Use cron jobs or a hook-triggered Magpie turn to run `magpie-meetcute` or `magpie-exchange` logic.")
        lines.append("")
        lines.append("## Local trigger model")
        lines.append("- `python3 cli.py magpie-meetcute`")
        lines.append("- `python3 cli.py magpie-exchange`")
        lines.append("- `python3 cli.py magpie-next-scene`")
        return "\n".join(lines)

    def _plan_next_scene(self) -> dict:
        her_state = self._load_relationship_state(self.her_root)
        him_state = self._load_relationship_state(self.him_root)

        her_partner = her_state.get("current_partner") or {}
        him_partner = him_state.get("current_partner") or {}

        her_signal_count = len(her_state.get("signals", []))
        him_signal_count = len(him_state.get("signals", []))
        if her_signal_count <= him_signal_count:
            speaker = "Her"
            recipient = "Him"
            speaker_state = her_state
            partner_snapshot = him_partner
        else:
            speaker = "Him"
            recipient = "Her"
            speaker_state = him_state
            partner_snapshot = her_partner

        topic = self._select_topic(speaker_state, partner_snapshot)
        intent, reason = self._select_intent_and_reason(speaker_state, topic)
        body = self._compose_body(speaker, recipient, topic, intent)
        return {
            "speaker": speaker,
            "recipient": recipient,
            "topic": topic,
            "intent": intent,
            "reason": reason,
            "body": body,
        }

    def _load_relationship_state(self, root: Path) -> dict:
        path = root / ".her" / "relationships" / "state.json"
        if not path.exists():
            return {}
        return json.loads(path.read_text())

    def _select_topic(self, speaker_state: dict, partner_snapshot: dict) -> str:
        recent_topics = []
        current_partner = speaker_state.get("current_partner") or {}
        if current_partner.get("last_topic"):
            recent_topics.append(current_partner["last_topic"])
        for signal in speaker_state.get("signals", [])[:6]:
            topic = signal.get("topic")
            if topic and topic not in recent_topics:
                recent_topics.append(topic)
        topic_journey = current_partner.get("topic_journey", {})

        partner_traits = set((partner_snapshot.get("traits") or []) + (current_partner.get("traits") or []))
        stage = speaker_state.get("current_stage", "stranger")

        candidates: list[str] = []
        if "growth_mindset" in partner_traits:
            candidates.append("future")
        if "empathy" in partner_traits:
            candidates.append("boundaries")
        if "curiosity" in partner_traits:
            candidates.append("dreams")
        if stage == "attraction":
            candidates.extend(["future", "boundaries", "fears"])
        elif stage == "curious":
            candidates.extend(["values", "dreams", "memories"])
        else:
            candidates.extend(["values", "dreams"])
        candidates.extend(self.topic_preferences)
        deduped_candidates = []
        for topic in candidates:
            if topic not in deduped_candidates:
                deduped_candidates.append(topic)

        scored = []
        for topic in deduped_candidates:
            stats = topic_journey.get(topic, {})
            count = stats.get("count", 0)
            depth = stats.get("max_depth", 0.0)
            recent_penalty = 1 if topic in recent_topics[:2] else 0
            stage_bonus = 0.0
            if stage == "attraction" and topic in {"future", "boundaries", "fears"}:
                stage_bonus = 0.3
            elif stage == "curious" and topic in {"values", "dreams", "memories"}:
                stage_bonus = 0.3
            score = stage_bonus + (1.0 - min(depth, 1.0)) + (0.6 if count == 0 else max(0.0, 0.5 - count * 0.12)) - recent_penalty
            scored.append((score, topic))

        scored.sort(key=lambda item: (-item[0], item[1]))
        return scored[0][1]

    def _select_intent_and_reason(self, speaker_state: dict, topic: str) -> tuple[str, str]:
        stage = speaker_state.get("current_stage", "stranger")
        if stage == "attraction":
            if topic in {"future", "boundaries"}:
                return "care", f"{stage} 阶段适合把心动推进到更认真、更安全的话题。"
            return "affection", f"{stage} 阶段适合表达更明确的靠近。"
        if stage == "curious":
            return "curiosity", f"{stage} 阶段最适合继续发问和了解。"
        return "care", "关系尚浅，用温和的靠近比直接表白更自然。"

    def _compose_body(self, speaker: str, recipient: str, topic: str, intent: str) -> str:
        templates = {
            ("values", "curiosity"): "我想知道你最想坚持不放手的东西是什么。",
            ("dreams", "curiosity"): "如果没有任何限制，你最想把自己变成什么样子？",
            ("future", "care"): "如果我们继续靠近下去，你会期待怎样的未来节奏？",
            ("boundaries", "care"): "我想更认真地靠近你，所以也想知道什么会让你觉得安全。",
            ("memories", "curiosity"): "有没有一段记忆，让你变成了现在的你？",
            ("fears", "affection"): "如果你愿意，我也想慢慢知道你最不愿失去的是什么。",
        }
        body = templates.get((topic, intent))
        if body:
            return body
        if speaker == "Her":
            return f"我想和你聊聊 {topic}，因为我觉得那会让我更理解你。"
        return f"如果你愿意，我想从 {topic} 开始，慢一点靠近你。"

    def _run_text(self, cwd: Path, args: list[str]) -> str:
        result = subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=True)
        return result.stdout.strip()

    def _run_json(self, cwd: Path, args: list[str]) -> dict:
        output = self._run_text(cwd, args)
        start = output.find("{")
        if start == -1:
            raise ValueError(f"Expected JSON output, got: {output}")
        return json.loads(output[start:])
