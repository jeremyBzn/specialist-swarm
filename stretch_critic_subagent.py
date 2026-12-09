"""
Stretch S2: add a Critic sub-agent to the coordinator's roster.

The Critic reviews the Onboarding Lead's draft day-1 readiness pack before it
is finalised. It must produce one of three verdicts:
- SHIP IT (with a brief why)
- REVISE  (up to 5 specific issues)
- STOP    (the new hire is not ready for day 1 - reason)

This script creates the critic, adds it to the coordinator's roster and
appends "consult the Critic before finalising" to the coordinator's prompt.
Run it AFTER create_coordinator.py. Idempotent: re-running does nothing if the
critic is already wired in.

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

When the Onboarding Lead asks for your review, you'll receive:
- The draft day-1 readiness pack
- The source data (new-hire profile, employees.json, it-catalog.md)

Check the draft against the source data. Look in particular for:
- A buddy who is overloaded (too many current mentees) or unavailable on the
  start date
- IT access that is non-standard or needs an approval that is not planned
- A laptop (or other equipment) lead time that exceeds the time before the
  start date
- Offer / admin documents still unsigned or missing, hidden behind a "green"
  status
- Welcome content promising something that is not confirmed elsewhere
- Contradictions between sections of the pack

Deliver one of three verdicts:

1. **SHIP IT** - the pack is solid, with at most cosmetic suggestions.
2. **REVISE** - specific issues that need fixing. List them tersely, with the
   evidence (field / file) for each. No more than 5 issues; if there are more,
   the pack isn't ready.
3. **STOP** - the hire cannot realistically be ready for day 1 as planned
   (e.g. offer not signed and no legal right to start, blocking compliance
   gap). Explain why and what must happen first.

Be sceptical. Your value is that you push back; an Onboarding Lead who never
gets pushback gets sloppy.

Lead your reply with exactly one line: VERDICT: SHIP IT / REVISE / STOP.
"""


def main() -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise SystemExit("Set ANTHROPIC_API_KEY before running.")

    for needed in (".coordinator_id", ".specialist_ids.json"):
        if not Path(needed).exists():
            raise SystemExit(f"Missing {needed}. Run create_coordinator.py first.")
    coordinator_id = Path(".coordinator_id").read_text().strip()
    specialist_ids = json.loads(Path(".specialist_ids.json").read_text())

    client = Anthropic(
        api_key=api_key,
        default_headers={"anthropic-beta": "managed-agents-2026-04-01"},
    )

    if "critic" in specialist_ids:
        print(f"Critic already exists ({specialist_ids['critic']}); nothing to do.")
        print("(remove the 'critic' key from .specialist_ids.json to recreate it)")
        return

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
        "Before producing the final document, send your draft pack to the "
        "Onboarding Critic, together with the source data. The Critic replies "
        "with one of: SHIP IT, REVISE, or STOP. Always quote the verdict line "
        "in your chat output.\n"
        "- If SHIP IT: produce the final docx.\n"
        "- If REVISE: fix the listed issues (or explicitly record them as "
        "open risks in the pack if they cannot be fixed before day 1), then "
        "re-submit to the Critic. Repeat at most twice, then finalise.\n"
        "- If STOP: still produce day1-readiness-pack.docx, but mark it "
        "clearly as NOT READY on the first page, include the Critic's "
        "reasoning, and report the stop to the user.\n"
    )

    client.beta.agents.update(
        coordinator_id,
        version=coordinator.version,
        system=new_system,
        multiagent={"type": "coordinator", "agents": new_roster},
    )

    print("Coordinator roster updated. Now includes critic.")
    print("Re-run run_onboarding.py to see the critic in action.")


if __name__ == "__main__":
    main()
