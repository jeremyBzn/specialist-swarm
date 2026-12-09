---
name: buddy-matching
description: Criteria and output format for choosing an onboarding buddy for a new Wavestone hire from the employee directory. Use whenever selecting, ranking or validating a buddy - covers seniority proximity, team, site, shared interests, availability and the maximum number of current mentees. Trigger on buddy, mentor, parrain/marraine or onboarding-partner questions.
---

# Buddy matching

Data: `employees.json` (includes `max_mentees_policy`) and the new-hire profile.

## Hard exclusions (reject, and say why)
1. The new hire's line manager (`is_new_hire_manager`) - a buddy must be outside the management line.
2. Not available on the start date (`available_dec_14` false or leave noted).
3. `current_mentees` >= `max_mentees_policy` (an overloaded buddy cannot take another mentee, even if the manager asks for them).
4. Seniority gap greater than 1 level, or buddy more junior than the hire.

## Scoring (for remaining candidates)
- Same site as the hire: +3 (otherwise remote buddy: flag it)
- Same team: +2; adjacent team: +1
- Seniority gap 0: +2; gap 1: +1
- Shared interests: +1 per shared interest (max 3)
- Fewer current mentees: +1 if 0 mentees

## Handling the manager's preference
If the manager proposes a buddy that fails a hard exclusion, reject it explicitly, explain the rule, and surface the conflict as a risk for the Onboarding Lead.

## Output format (max ~300 words)
1. RECOMMENDED BUDDY: name + 3 reasons grounded in the data + current load
2. RUNNER-UP: name + why not first
3. REJECTED: each rejected candidate (incl. the manager's pick) with the rule breached
4. RISKS & mitigation
