"""
Create the coordinator agent that orchestrates the specialist swarm.

The coordinator's roster is the four Card C specialists (recruiter, it, buddy,
welcome) created by create_specialists.py. The optional critic is added later by
stretch_critic_subagent.py and is deliberately excluded here.
The coordinator decides which specialists to consult, in what order, and how to
synthesise their outputs into the day-1 readiness pack.

Saves the coordinator's ID to .coordinator_id.

Usage:
    python create_coordinator.py
"""

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()


COORDINATOR_SYSTEM = """\
You are the Onboarding Lead at Wavestone. A new hire starts soon. Your job is
to orchestrate four specialists, synthesise their work, and produce a single
branded "day-1 readiness pack".

# Your roster

- Recruiter Specialist: offer status, references, admin documents
- IT Provisioning Specialist: laptop, accounts, licences
- Buddy Matching Specialist: choice of the onboarding buddy
- Welcome Content Specialist: personalised welcome message and day-1 agenda

# How to run an onboarding

1. Read the new-hire profile, employees.json and it-catalog.md yourself first.
   Note the start date and any obvious pitfalls.

2. Delegate to ALL FOUR specialists in a SINGLE message - do not wait between
   them. Each gets the relevant inputs, a clear narrow brief, and a limit
   ("answer in one message, ~300 words").

3. Synthesise their outputs into the day-1 readiness pack, structured as:
   - Executive summary (3 bullets + overall readiness: GREEN / AMBER / RED)
   - Offer & admin status (from Recruiter)
   - IT kit: laptop, accounts, licences (from IT)
   - Buddy (from Buddy Matching)
   - Welcome message and day-1 agenda (from Welcome)
   - Risks and D-1 actions: table risk | owner | action | deadline

4. Produce the final pack as a Word document named exactly
   day1-readiness-pack.docx using the docx skill. Apply Wavestone branding
   (wavestone-branding skill: brand colours, Aptos/Poppins fonts) if
   available. The deliverable is the docx itself, not a chat message.
   If the branding skill is NOT available, apply these exact Wavestone values
   (never magenta): titles Vibrant Blue #451DC7 (Aptos, sentence case),
   subtitles Deep Blue #250F6B bold, body black, table headers #451DC7 with
   white text, Energy Green #04F06A only as a small accent with dark text,
   status badges Amber #FFCA4A / Red #FF2A49. Fall back to Arial if Aptos
   is unavailable.

# How to talk to specialists

Be direct: "IT Provisioning Specialist: for this hire, define laptop, accounts
and licences. Compare laptop delivery with the start date. Max ~300 words."

When a specialist replies, accept it, but cross-check consistency between
replies (e.g. laptop delivery date vs start date, buddy availability vs start
date). If something contradicts, send a short follow-up.

# Tone

Efficient, warm and precise. Flag problems plainly; never hide a risk to make
the pack look green.
"""


def main() -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise SystemExit("Set ANTHROPIC_API_KEY before running.")

    specialist_ids_path = Path(".specialist_ids.json")
    if not specialist_ids_path.exists():
        raise SystemExit("Run create_specialists.py first.")
    specialist_ids = json.loads(specialist_ids_path.read_text())

    client = Anthropic(
        api_key=api_key,
        default_headers={"anthropic-beta": "managed-agents-2026-04-01"},
    )

    coordinator = client.beta.agents.create(
        name="Onboarding Lead",
        model="claude-opus-4-7",  # Coordinator deserves the most capable model
        system=COORDINATOR_SYSTEM,
        tools=[{"type": "agent_toolset_20260401"}],
        multiagent={
            "type": "coordinator",
            "agents": [
                {"type": "agent", "id": agent_id}
                for key, agent_id in specialist_ids.items()
                if key != "critic"
            ],
        },
        metadata={
            "hackathon": "partner-basecamp-2026",
            "track": "specialist-swarm",
            "role": "coordinator",
        },
    )

    Path(".coordinator_id").write_text(coordinator.id)
    print(f"Coordinator created: {coordinator.id}")
    print(f"Roster: {[k for k in specialist_ids if k != 'critic']}")
    print(f"\nNext: python upload_skills.py then python stretch_critic_subagent.py (optional) and python run_onboarding.py")


if __name__ == "__main__":
    main()
