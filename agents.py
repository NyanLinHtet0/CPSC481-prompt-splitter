"""Agent functions for the mini research pipeline.

This file contains the logic that actually uses the prompts.
- prompts/ stores prompt templates
- agents.py fills those templates and calls the model
- main.py controls the order of the pipeline
"""

from __future__ import annotations

import json
import re
from typing import Any

from config import DEMO_MODE, PLANNER_MODEL, RESEARCHER_MODEL, SYNTHESIZER_MODEL
from prompts import PLANNER_PROMPT, RESEARCHER_PROMPT, SYNTHESIZER_PROMPT


def _strip_json_fence(text: str) -> str:
    """Remove ```json fences if the model adds them anyway."""
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


def _parse_json_response(text: str) -> dict[str, Any]:
    cleaned = _strip_json_fence(text)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as error:
        raise ValueError(
            "Planner did not return valid JSON. Try running again or make the planner prompt stricter.\n\n"
            f"Raw response:\n{cleaned}"
        ) from error


def call_model(prompt: str, model: str) -> str:
    """Call Gemini using the official Google GenAI SDK.

    This is only used when DEMO_MODE=false.
    The API key should be stored in the environment as GEMINI_API_KEY.
    """
    try:
        from google import genai
    except ImportError as error:
        raise ImportError(
            "Missing dependency. Run: pip install -r requirements.txt"
        ) from error

    client = genai.Client()
    response = client.models.generate_content(model=model, contents=prompt)
    return response.text or ""


def planner_agent(master_prompt: str) -> dict[str, Any]:
    """Agent 1: Analyze the big request and produce a structured plan."""
    if DEMO_MODE:
        return {
            "main_goal": "Explain how small AI models can help students complete large tasks more efficiently.",
            "audience": "College students",
            "output_type": "5-minute presentation outline",
            "constraints": [
                "Keep the explanation simple",
                "Make it useful for students",
                "Show the 3-agent pipeline clearly",
            ],
            "important_fields": [
                "task splitting",
                "small AI models",
                "student productivity",
                "research workflow",
            ],
            "possible_subtopics": [
                "Task splitting",
                "Focused sequential research",
                "Final synthesis",
                "Quality checking",
                "Limitations of small models",
            ],
            "selected_subtopics": [
                "Task splitting",
                "Focused sequential research",
                "Final synthesis and quality checking",
            ],
            "research_prompts": [
                "Explain how task splitting helps students use small AI models to complete large assignments more efficiently.",
                "Explain how focused sequential research makes small AI models more useful for student work.",
                "Explain how final synthesis and quality checking can combine AI-generated notes into a useful presentation outline.",
            ],
        }

    prompt = PLANNER_PROMPT.format(master_prompt=master_prompt)
    response = call_model(prompt, model=PLANNER_MODEL)
    return _parse_json_response(response)


def researcher_agent(research_prompt: str) -> str:
    """Agent 2: Research one focused prompt."""
    if DEMO_MODE:
        prompt_lower = research_prompt.lower()

        if "task splitting" in prompt_lower:
            return """Subtopic:
Task splitting

Key points:
- Large assignments become easier when broken into smaller tasks.
- Smaller models perform better when the instruction is narrow and specific.
- Task splitting makes the workflow easier to inspect and debug.

Examples:
- Instead of asking for a full research presentation, ask for topic analysis first.
- A student can split work into planning, note generation, outline creation, and revision.

Limitations:
- Bad task splitting can create missing context.
- The student still needs to check whether the smaller outputs fit the main goal.

Why this matters to the final answer:
Task splitting is the main reason smaller models can handle large projects. The model is not solving everything at once; it is solving one clear part at a time."""

        if "sequential" in prompt_lower or "focused" in prompt_lower:
            return """Subtopic:
Focused sequential research

Key points:
- Sequential research lets the bot process one subtopic at a time.
- This reduces prompt complexity and makes each model call easier.
- The output from each step can be saved and reviewed before synthesis.

Examples:
- Research prompt 1 studies planning.
- Research prompt 2 studies student productivity.
- Research prompt 3 studies synthesis and quality checking.

Limitations:
- Sequential work can be slower than one big prompt.
- If one research step is weak, the final answer may also be weak.

Why this matters to the final answer:
Sequential research shows how a simple pipeline can make small models useful without building a complicated autonomous bot."""

        return """Subtopic:
Final synthesis and quality checking

Key points:
- Synthesis turns separate notes into one coherent answer.
- The synthesizer removes repetition and organizes the final output for the audience.
- Quality checking helps avoid unsupported claims and keeps the answer focused.

Examples:
- Three research notes can become a 5-minute presentation outline.
- Repeated points can be merged into one stronger slide.

Limitations:
- The synthesizer can still miss errors from earlier steps.
- Human review is still needed before presenting.

Why this matters to the final answer:
The final output is only useful if the separate research notes become one clear and logical answer."""

    prompt = RESEARCHER_PROMPT.format(research_prompt=research_prompt)
    return call_model(prompt, model=RESEARCHER_MODEL)


def synthesizer_agent(
    master_prompt: str,
    plan: dict[str, Any],
    research_notes: list[str],
) -> str:
    """Agent 3: Combine everything into a final cohesive output."""
    if DEMO_MODE:
        return """# Small Models as Research Assistants

## Slide 1: The Problem
Large academic tasks are difficult because they combine planning, research, organization, writing, and revision. Students often struggle when they try to complete the whole task at once.

## Slide 2: The Main Idea
Instead of asking one model to solve the entire task, the system splits the work into three smaller roles: Planner, Researcher, and Synthesizer.

## Slide 3: Agent 1 — Planner
The Planner reads the big research question, identifies the main goal, audience, output type, constraints, and possible subtopics. Then it chooses the three most useful research areas and turns them into focused prompts.

## Slide 4: Agent 2 — Researcher
The Researcher handles one focused prompt at a time. This makes smaller AI models more useful because each task is narrow, specific, and easier to answer.

## Slide 5: Agent 3 — Synthesizer
The Synthesizer combines the research notes into one final answer. It removes repetition, keeps the audience in mind, and turns the notes into a clear presentation outline.

## Slide 6: Benefits
This approach makes small models easier to control, easier to debug, and more useful for large student tasks. Each stage can be inspected before moving to the next step.

## Slide 7: Limitations
The system still depends on prompt quality. If the Planner chooses weak subtopics or the Researcher gives shallow notes, the final output will be weaker. Human review is still necessary.

## Conclusion
Small AI models become more powerful when large tasks are broken into smaller, clearer steps. The goal is not to make one model do everything, but to divide the work into planning, focused research, and synthesis.
"""

    prompt = SYNTHESIZER_PROMPT.format(
        master_prompt=master_prompt,
        plan=json.dumps(plan, indent=2, ensure_ascii=False),
        research_notes="\n\n---\n\n".join(research_notes),
    )
    return call_model(prompt, model=SYNTHESIZER_MODEL)
