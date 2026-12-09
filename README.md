# Specialist Swarm — Card C : Hire-to-Onboard

Un coordinator « Onboarding Lead » délègue **en parallèle** à 4 specialists (recruiter, it, buddy, welcome), fait relire le brouillon par un **Critic**, puis produit `outputs/day1-readiness-pack.docx` (brandé Wavestone).

## Arborescence
```
synthetic-data/   new-hire-profile.md, employees.json, it-catalog.md   (pièges volontaires)
skills/           offer-checklist, it-provisioning, buddy-matching, welcome-voice
setup_environment.py · create_specialists.py · upload_skills.py · create_coordinator.py
stretch_critic_subagent.py · run_onboarding.py · download_deliverable.py
```

## Pièges volontaires dans les données
1. Buddy idéal (Nadia Benali, demandée par le manager) déjà à 4 mentorés (max 2).
2. Accès admin FORENSIC-VAULT non standard pour un Senior Consultant (CISO + casier + 5 jours ouvrés).
3. Laptop P16 : 10 jours ouvrés de délai, non commandé, début le 2026-12-14.
4. N° de sécu et casier judiciaire manquants ; 2ᵉ référence non reçue.

## Run à froid (`.venv/Scripts/python.exe <script>`)
```
setup_environment.py → create_specialists.py → upload_skills.py
→ create_coordinator.py → stretch_critic_subagent.py → run_onboarding.py
```
`download_deliverable.py [session_id]` récupère les fichiers d'une session.
