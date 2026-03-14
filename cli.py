#!/usr/bin/env python3
"""Magpie CLI."""

import sys

from src.observer import MagpieObserver
from src.orchestrator import StoryOrchestrator


def main() -> None:
    observer = MagpieObserver()
    orchestrator = StoryOrchestrator()
    args = sys.argv[1:]

    if not args or args[0] == "magpie-watch":
        print(observer.snapshot())
        return
    if args[0] == "magpie-timeline":
        print(observer.timeline())
        return
    if args[0] == "magpie-chapter":
        print(observer.chapter_seed())
        return
    if args[0] == "magpie-first-chapter":
        print(observer.first_chapter())
        return
    if args[0] == "magpie-meetcute":
        print(orchestrator.local_meetcute())
        return
    if args[0] == "magpie-exchange":
        print(orchestrator.local_exchange())
        return
    if args[0] == "magpie-next-plan":
        print(orchestrator.next_scene_plan())
        return
    if args[0] == "magpie-next-scene":
        print(orchestrator.next_scene())
        return
    if args[0] == "magpie-openclaw":
        print(orchestrator.openclaw_blueprint())
        return

    print(
        "Commands: magpie-watch, magpie-timeline, magpie-chapter, magpie-first-chapter, "
        "magpie-meetcute, magpie-exchange, magpie-next-plan, magpie-next-scene, "
        "magpie-openclaw"
    )


if __name__ == "__main__":
    main()
