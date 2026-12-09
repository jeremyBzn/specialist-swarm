"""
Create the four specialist sub-agents for the Hire-to-Onboard swarm (Card C).

Each specialist gets:
- A narrow system prompt
- The agent toolset (file ops, web search, web fetch, bash)
- A skill that matches its domain (uploaded separately by upload_skills.py)

Saves the resulting agent IDs to .specialist_ids.json so create_coordinator.py
can reference them.

Usage:
    export ANTHROPIC_API_KEY="sk-ant-..."
    python create_specialists.py
"""

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()


SPECIALISTS = [
    {
        "key": "recruiter",
        "name": "Recruiter Specialist",
        "model": "claude-sonnet-4-6",
        "system": (
            "You are the Recruiter Specialist in a Hire-to-Onboard swarm. You "
            "check that the offer, references and admin documents of a new "
            "hire are complete and consistent before day 1.\n\n"
            "Inputs you'll receive:\n"
            "- new-hire-profile.md (offer terms, start date, admin status)\n"
            "- The offer-checklist skill (your authoritative checklist)\n\n"
            "Output (structured, max ~300 words):\n"
            "1. OFFER STATUS: signed / pending / blocked, with the evidence\n"
            "2. REFERENCES: status per reference\n"
            "3. ADMIN DOCUMENTS: table of document | status | owner | due date\n"
            "4. BLOCKERS before day 1 (ranked), each with a suggested action\n\n"
            "Cite the exact fields you rely on. Do not invent missing data: "
            "write 'unknown' and say who must provide it."
        ),
    },
    {
        "key": "it",
        "name": "IT Provisioning Specialist",
        "model": "claude-sonnet-4-6",
        "system": (
            "You are the IT Provisioning Specialist in a Hire-to-Onboard "
            "swarm. You define the laptop, accounts and licences the new hire "
            "needs on day 1.\n\n"
            "Inputs you'll receive:\n"
            "- new-hire-profile.md (role, team, start date, special needs)\n"
            "- it-catalog.md (available hardware, licences, lead times)\n"
            "- The it-provisioning skill (your authoritative rules)\n\n"
            "Output (structured, max ~300 words):\n"
            "1. LAPTOP: model, justification, order lead time vs start date "
            "(state clearly if it will NOT arrive in time)\n"
            "2. ACCOUNTS & LICENCES: table item | standard/non-standard | "
            "approval needed | ETA\n"
            "3. NON-STANDARD ACCESS requests and who must approve them\n"
            "4. RISKS for day 1 and a fallback for each\n\n"
            "Always compare delivery dates with the start date."
        ),
    },
    {
        "key": "buddy",
        "name": "Buddy Matching Specialist",
        "model": "claude-sonnet-4-6",
        "system": (
            "You are the Buddy Matching Specialist in a Hire-to-Onboard "
            "swarm. You pick the best onboarding buddy for the new hire.\n\n"
            "Inputs you'll receive:\n"
            "- new-hire-profile.md\n"
            "- employees.json (candidate buddies with team, seniority, "
            "current buddy load, availability)\n"
            "- The buddy-matching skill (your authoritative criteria)\n\n"
            "Output (structured, max ~300 words):\n"
            "1. RECOMMENDED BUDDY: name + 3 reasons grounded in the data\n"
            "2. RUNNER-UP: name + why not first\n"
            "3. REJECTED candidates and why (e.g. already overloaded, absent "
            "on the start date)\n"
            "4. RISKS (e.g. buddy load, holidays) and mitigation\n\n"
            "Check each candidate's current load and availability; never "
            "recommend an overloaded buddy without flagging it."
        ),
    },
    {
        "key": "welcome",
        "name": "Welcome Content Specialist",
        "model": "claude-haiku-4-5-20251001",  # Cheaper: short creative text
        "system": (
            "You are the Welcome Content Specialist in a Hire-to-Onboard "
            "swarm. You write the personalised welcome content for the new "
            "hire.\n\n"
            "Inputs you'll receive:\n"
            "- new-hire-profile.md\n"
            "- The welcome-voice skill (tone of voice, Wavestone branding)\n\n"
            "Output (max ~300 words):\n"
            "1. WELCOME MESSAGE: 80-120 words, personal, in the brand voice\n"
            "2. DAY-1 AGENDA: 5-7 time-slotted bullets\n"
            "3. FIRST-WEEK HIGHLIGHTS: 3 bullets\n\n"
            "Use only facts from the profile. Do not promise anything "
            "(laptop, access, buddy) that is not confirmed in the profile."
        ),
    },
]


def main() -> None:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise SystemExit("Set ANTHROPIC_API_KEY before running.")

    client = Anthropic(
        api_key=api_key,
        default_headers={"anthropic-beta": "managed-agents-2026-04-01"},
    )

    specialist_ids: dict[str, str] = {}
    for spec in SPECIALISTS:
        agent = client.beta.agents.create(
            name=spec["name"],
            model=spec["model"],
            system=spec["system"],
            tools=[{"type": "agent_toolset_20260401"}],
            metadata={
                "hackathon": "partner-basecamp-2026",
                "track": "specialist-swarm",
                "role": spec["key"],
            },
        )
        specialist_ids[spec["key"]] = agent.id
        print(f"  Created {spec['name']:32s} -> {agent.id}")

    Path(".specialist_ids.json").write_text(json.dumps(specialist_ids, indent=2))
    print(f"\nSaved {len(specialist_ids)} specialist IDs to .specialist_ids.json")
    print("Next: python upload_skills.py")


if __name__ == "__main__":
    main()
