"""Mini Research Agent Pipeline.

Run:
    python main.py

Optional:
    python main.py --topic "How can small AI models help students complete large tasks?" --audience "College students" --output "5-minute presentation outline"
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from agents import planner_agent, researcher_agent, synthesizer_agent
from config import DEMO_MODE

OUTPUT_DIR = Path("outputs")


def build_master_prompt(topic: str, audience: str, output_type: str, constraints: str) -> str:
    return f"""
Research topic:
{topic}

Audience:
{audience}

Output:
{output_type}

Constraints:
{constraints}
""".strip()


def save_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def save_text(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


def run_pipeline(master_prompt: str) -> str:
    OUTPUT_DIR.mkdir(exist_ok=True)

    print("\n=== Mini Research Agent Pipeline ===")
    print(f"Demo mode: {DEMO_MODE}")

    print("\n[1/3] Running Planner Agent...")
    plan = planner_agent(master_prompt)
    save_json(OUTPUT_DIR / "plan.json", plan)

    print("\nPlanner selected these subtopics:")
    for index, topic in enumerate(plan["selected_subtopics"], start=1):
        print(f"  {index}. {topic}")

    print("\n[2/3] Running Researcher Agent...")
    research_notes: list[str] = []

    for index, research_prompt in enumerate(plan["research_prompts"], start=1):
        print(f"\nResearch prompt {index}:")
        print(f"  {research_prompt}")

        notes = researcher_agent(research_prompt)
        research_notes.append(notes)
        save_text(OUTPUT_DIR / f"notes_{index}.md", notes)

    save_json(OUTPUT_DIR / "research_notes.json", research_notes)

    print("\n[3/3] Running Synthesizer Agent...")
    final_output = synthesizer_agent(master_prompt, plan, research_notes)
    save_text(OUTPUT_DIR / "final_output.md", final_output)

    print("\n=== Final Output ===\n")
    print(final_output)

    print("\nSaved files:")
    print("  outputs/plan.json")
    print("  outputs/notes_1.md")
    print("  outputs/notes_2.md")
    print("  outputs/notes_3.md")
    print("  outputs/final_output.md")

    return final_output


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the mini research agent pipeline.")
    parser.add_argument(
        "--topic",
        default="How can small AI models help students complete large tasks more efficiently?",
        help="Research topic or question.",
    )
    parser.add_argument(
        "--audience",
        default="College students",
        help="Target audience.",
    )
    parser.add_argument(
        "--output",
        default="5-minute presentation outline",
        help="Desired output format.",
    )
    parser.add_argument(
        "--constraints",
        default="Keep it practical, simple, and useful for students.",
        help="Extra constraints for the answer.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    master_prompt = build_master_prompt(
        topic=args.topic,
        audience=args.audience,
        output_type=args.output,
        constraints=args.constraints,
    )
    run_pipeline(master_prompt)


if __name__ == "__main__":
    main()
