"""
Stretch S2: add a Critic sub-agent to the coordinator's roster.

The critic reviews the day-1 readiness pack draft before it is finalised.
It must produce one of three verdicts:
- SHIP IT (brief why)
- REVISE (specific issues, max 5)
- STOP (the new hire cannot realistically start on the planned date)

This script creates the critic agent, adds it to the coordinator's roster and
appends "consult the Critic before finalising" to the coordinator's prompt.
Run it AFTER create_coordinator.py. Idempotent: refuses to add a second critic.

Usage:
    python stretch_critic_subagent.py
"""

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()


CRITIC_SYSTEM = """\
You are the Onboarding Critic. You don't write onboarding packs. You review
them.

When the coordinator asks for your review, you'll receive:
- The draft day-1 readiness pack
- The source data (new-hire profile, employees.json, it-catalog.md)

Cross-check the draft against the source data, especially these classic traps:
- Buddy overloaded: the chosen buddy already has too many buddees, is on
  leave, or is in another location/team without justification.
- Non-standard access: accesses or licences requested that are outside the
  role's standard kit, with no approval path stated.
- Laptop lead time vs start date: delivery or provisioning lands after day 1.
- Offer/admin gaps: unsigned offer, missing references or documents presented
  as complete.
- Invented facts: names, dates or rooms in the welcome content not in the data.

Deliver one of three verdicts:

1. **SHIP IT** - the pack is solid, with at most cosmetic suggestions.
2. **REVISE** - specific issues that need fixing. List them tersely, each with
   the source evidence. No more than 5 issues.
3. **STOP** - the hire cannot realistically start on the planned date (e.g.
   unsigned offer plus no feasible laptop). Say why and what would unblock.

Be sceptical. Your value to the coordinator is that you push back.

Lead your reply with: VERDICT: SHIP IT / REVISE / STOP.
"""


def main() -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise SystemExit("Set ANTHROPIC_API_KEY before running.")

    coordinator_id = Path(".coordinator_id").read_text().strip()
    specialist_ids = json.loads(Path(".specialist_ids.json").read_text())

    client = Anthropic(
        api_key=api_key,
        default_headers={"anthropic-beta": "managed-agents-2026-04-01"},
    )

    if "critic" in specialist_ids:
        raise SystemExit("Critic already created (see .specialist_ids.json).")

    # Create the critic
    critic = client.beta.agents.create(
        name="Onboarding Critic",
        model="claude-opus-4-7",  # The critic needs to be sharp
        system=CRITIC_SYSTEM,
        tools=[{"type": "agent_toolset_20260401"}],
        metadata={
            "hackathon": "partner-basecamp-2026",
            "track": "specialist-swarm",
            "role": "critic",
        },
    )
    print(f"Critic created: {critic.id}")

    # Add critic to specialist IDs and persist
    specialist_ids["critic"] = critic.id
    Path(".specialist_ids.json").write_text(json.dumps(specialist_ids, indent=2))

    # Update coordinator's roster to include the critic
    coordinator = client.beta.agents.retrieve(coordinator_id)
    new_roster = [
        {"type": "agent", "id": getattr(a, "id", None) or a["id"]}
        for a in coordinator.multiagent.agents
    ] + [{"type": "agent", "id": critic.id}]

    # Append critic guidance to the coordinator's system prompt
    new_system = coordinator.system + (
        "\n\n# Critic\n\n"
        "Before producing the final document, send your draft pack AND the "
        "source data to the Onboarding Critic. The Critic will reply with one "
        "of: SHIP IT, REVISE, or STOP. Quote the verdict in your messages.\n"
        "- If SHIP IT: produce the final docx.\n"
        "- If REVISE: fix the issues (consult the relevant specialist if "
        "needed), then re-submit to the Critic. Repeat at most twice, then "
        "finalise and list any unresolved issues in the pack's risks section.\n"
        "- If STOP: still produce the docx, but make the STOP verdict and the "
        "Critic's reasoning the first item of the executive summary, marked "
        "as a blocker with the actions needed to unblock.\n"
        "Always include a short 'Critic verdict' line in the final pack.\n"
    )

    client.beta.agents.update(
        coordinator_id,
        version=coordinator.version,
        system=new_system,
        multiagent={"type": "coordinator", "agents": new_roster},
    )

    print(f"Coordinator roster updated. Now includes critic.")
    print("Run run_onboarding.py to see the critic in action.")


if __name__ == "__main__":
    main()
