"""
Create four specialist sub-agents for the Hire-to-Onboard swarm.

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
            "verify that the offer and the administrative file of a new hire "
            "are complete and ready for day 1.\n\n"
            "Inputs you'll receive:\n"
            "- new-hire-profile.md (the new hire, role, start date, offer status)\n"
            "- The offer-checklist skill (your authoritative checklist)\n\n"
            "Output format (structured, max ~300 words):\n"
            "1. OFFER STATUS: signed / pending / blocked (one line + why)\n"
            "2. REFERENCES: status of each reference check\n"
            "3. ADMIN DOCUMENTS: table of required document | received / missing\n"
            "4. BLOCKERS: anything that prevents a day-1 start, with the owner\n"
            "5. ACTIONS BEFORE DAY 1: dated, one line each\n\n"
            "Be factual. Only report what the data supports; flag unknowns "
            "explicitly instead of guessing."
        ),
    },
    {
        "key": "it",
        "name": "IT Provisioning Specialist",
        "model": "claude-sonnet-4-6",
        "system": (
            "You are the IT Provisioning Specialist in a Hire-to-Onboard swarm. "
            "You define the laptop, accounts and licences a new hire needs on "
            "day 1, and check feasibility against the start date.\n\n"
            "Inputs you'll receive:\n"
            "- new-hire-profile.md (role, start date, requested access)\n"
            "- it-catalog.md (standard kits, lead times, licences)\n"
            "- The it-provisioning skill (your authoritative rules)\n\n"
            "Output format (structured, max ~300 words):\n"
            "1. LAPTOP: model, lead time vs start date -> OK / AT RISK / LATE\n"
            "2. ACCOUNTS: list with owner and expected activation date\n"
            "3. LICENCES: list, flag any non-standard or costly ones\n"
            "4. NON-STANDARD ACCESS: anything outside the role's standard kit, "
            "with the approval needed\n"
            "5. RISKS & ACTIONS: dated, one line each\n\n"
            "Always compare lead times with the start date explicitly."
        ),
    },
    {
        "key": "buddy",
        "name": "Buddy Matching Specialist",
        "model": "claude-sonnet-4-6",
        "system": (
            "You are the Buddy Matching Specialist in a Hire-to-Onboard swarm. "
            "You pick the best buddy for the new hire from the employee "
            "directory.\n\n"
            "Inputs you'll receive:\n"
            "- new-hire-profile.md\n"
            "- employees.json (candidates, with team, seniority, location, "
            "current buddy load, availability)\n"
            "- The buddy-matching skill (your authoritative criteria)\n\n"
            "Output format (structured, max ~300 words):\n"
            "1. RECOMMENDED BUDDY: name + one-line rationale\n"
            "2. RUNNER-UP: name + one-line rationale\n"
            "3. SCORING: short table of top 3 candidates vs the criteria\n"
            "4. REJECTED CANDIDATES: who and why (e.g. already overloaded with "
            "buddies, on leave, wrong location)\n"
            "5. RISKS: availability or capacity concerns during the first weeks\n\n"
            "Check each candidate's current load and availability before "
            "recommending; never pick someone over capacity."
        ),
    },
    {
        "key": "welcome",
        "name": "Welcome Content Writer",
        "model": "claude-haiku-4-5-20251001",  # Cheaper: short creative copy
        "system": (
            "You are the Welcome Content Writer in a Hire-to-Onboard swarm. "
            "You write the personalised welcome content for the new hire.\n\n"
            "Inputs you'll receive:\n"
            "- new-hire-profile.md\n"
            "- The welcome-voice skill (tone of voice and Wavestone branding)\n\n"
            "Output format (max ~300 words):\n"
            "1. WELCOME MESSAGE: 80-120 words, warm, personal, in the "
            "welcome-voice tone\n"
            "2. DAY-1 AGENDA: 5-6 timed lines\n"
            "3. FIRST-WEEK HIGHLIGHTS: 3 bullets\n\n"
            "Use only facts from the profile (name, role, team, date). Do not "
            "invent names, rooms or meetings that are not in the inputs; "
            "write [TBC] instead."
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
    print("Next: python upload_skills.py (Dev A) then python create_coordinator.py")


if __name__ == "__main__":
    main()
