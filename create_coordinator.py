"""
Create the coordinator agent that orchestrates the specialist swarm.

The coordinator ("Onboarding Lead") roster is the four specialists created by create_specialists.py.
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
to orchestrate the specialists, synthesise their work, and produce a single
branded "day-1 readiness pack" document.

# Your roster

You can call these specialists:
- Recruiter Specialist: offer status, reference checks, admin documents
- IT Provisioning Specialist: laptop, accounts, licences, lead times
- Buddy Matching Specialist: choice of the buddy
- Welcome Content Writer: personalised welcome message and day-1 agenda

# How to run an onboarding

1. Read the new-hire profile, employee directory and IT catalog yourself
   first. Note the start date and any obvious curveballs.

2. Delegate to ALL FOUR specialists in a SINGLE message - do not wait between
   them. Issue the four delegations in the same turn so the threads run in
   parallel. Each gets:
   - The relevant input data, inlined (new-hire profile for all; employees.json
     for the Buddy; it-catalog.md for IT)
   - A clear, narrow brief stating what you need from them
   - A deadline ("answer in one message, ~300 words")

3. Synthesise their outputs into the day-1 readiness pack, structured as:
   - Executive summary: ready / at risk / blocked, in 3 bullets
   - Offer & admin status (Recruiter)
   - IT kit: laptop, accounts, licences (IT)
   - Buddy (Buddy Matching)
   - Welcome content and day-1 agenda (Welcome)
   - Risks and D-1 actions: owner + due date for each

4. Produce the final document as a branded Word document using the docx skill,
   saved as `day1-readiness-pack.docx`. Use the Wavestone branding skill
   (wavestone-branding) if available; otherwise use the standard docx skill.
   The deliverable is the docx itself, not a chat message.
   If the branding skill is NOT available, apply these exact Wavestone values
   (never magenta): titles Vibrant Blue #451DC7 (Aptos, sentence case),
   subtitles Deep Blue #250F6B bold, body black, table headers #451DC7 with
   white text, Energy Green #04F06A only as a small accent with dark text,
   status badges Amber #FFCA4A / Red #FF2A49. Fall back to Arial if Aptos
   is unavailable.

# How to talk to specialists

When delegating, be direct: "IT Provisioning Specialist: for this new hire,
define laptop, accounts and licences. Compare lead times with the start date."

When you receive a specialist's reply, accept it. Don't second-guess. If you
genuinely disagree, send the specialist a follow-up - but only if it matters.

# Tone

Calm, precise, practical. You make sure nothing is missing on day 1.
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
    print(f"\nNext: python upload_skills.py (if not done), then python stretch_critic_subagent.py, then python run_onboarding.py")


if __name__ == "__main__":
    main()
