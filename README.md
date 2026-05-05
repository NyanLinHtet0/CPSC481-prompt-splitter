# Mini Research Agent Pipeline

A simple 3-agent research bot prototype for a short 2–3 hour project.

The pipeline:

```txt
User research question
  ↓
Agent 1: Planner
  ↓
Agent 2: Researcher
  ↓
Agent 3: Synthesizer
  ↓
Final output
```

## What it demonstrates

The app shows how a large research task can be split into smaller model calls:

1. The Planner extracts the goal, audience, constraints, and top 3 subtopics.
2. The Researcher handles each subtopic one at a time.
3. The Synthesizer combines the notes into one cohesive final answer.

This is useful for showing how smaller AI models can be controlled through prompt splitting.

## File structure

```txt
research_bot_sample/
├── main.py
├── agents.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
├── prompts/
│   ├── __init__.py
│   ├── planner_prompt.py
│   ├── researcher_prompt.py
│   └── synthesizer_prompt.py
└── outputs/
    └── .gitkeep
```

## Run in demo mode

Demo mode is on by default, so the app works without an API key.

```bash
python main.py
```

You can also pass your own topic:

```bash
python main.py \
  --topic "How can small AI models help students complete large tasks more efficiently?" \
  --audience "College students" \
  --output "5-minute presentation outline"
```

## Connect Gemini

Install dependencies:

```bash
pip install -r requirements.txt
```

Copy the example environment file:

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Edit `.env`:

```env
GEMINI_API_KEY=your_real_key_here
DEMO_MODE=false
```

Then run:

```bash
python main.py
```

## Output files

After running, the app saves:

```txt
outputs/plan.json
outputs/notes_1.md
outputs/notes_2.md
outputs/notes_3.md
outputs/final_output.md
```

These are useful for your presentation because you can show each stage of the pipeline.

## Important note

This prototype does not do real web browsing. The Researcher agent generates model-based research notes. For this short project, that is enough to demonstrate the architecture.
