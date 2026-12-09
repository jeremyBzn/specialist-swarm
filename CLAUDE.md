# CLAUDE.md — Specialist Swarm (Card C : Hire-to-Onboard)

Hackathon à 2 développeurs. Un coordinator « Onboarding Lead » délègue en parallèle à 4 specialists (chacun avec son skill), puis produit un **day-1 readiness pack** en .docx brandé Wavestone. Stretch visés : **S4** (fan-out parallèle) et **S2** (Critic).

Plans détaillés : [PLAN-DEV-A.md](PLAN-DEV-A.md) (contenu/skills) et [PLAN-DEV-B.md](PLAN-DEV-B.md) (orchestration/Critic). Contexte d'origine : [README.md](README.md), [scenario-cards.md](scenario-cards.md), [stretch-goals.md](stretch-goals.md).

## Contrat commun (ne pas changer sans prévenir l'autre dev)
| Specialist (clé) | Rôle | Skill (dossier dans `skills/`) |
|---|---|---|
| `recruiter` | Offre, références, pièces admin | `offer-checklist` |
| `it` | Laptop, comptes, licences | `it-provisioning` |
| `buddy` | Choix du buddy | `buddy-matching` |
| `welcome` | Contenu d'accueil | `welcome-voice` (+ branding Wavestone) |
| `critic` (stretch) | Relecture adverse | — |

- Données : `synthetic-data/new-hire-profile.md`, `employees.json`, `it-catalog.md`
- Livrable : `outputs/day1-readiness-pack.docx`
- Les clés ci-dessus sont utilisées à l'identique dans `create_specialists.py`, `upload_skills.py` et `create_coordinator.py`.

## Répartition des fichiers (propriété disjointe = pas de conflits de merge)
- **Dev A** (`feat/content-skills`) : `synthetic-data/*`, `skills/*`, `upload_skills.py`, `download_deliverable.py`, `README.md`, `scenario-cards.md`
- **Dev B** (`feat/orchestration`) : `create_specialists.py`, `create_coordinator.py`, `run_onboarding.py` (ex `run_deal_desk.py`), `stretch_critic_subagent.py`, `setup_environment.py`
- **Partagés (modifiés ensemble, sur `main` uniquement)** : `CLAUDE.md`, `.gitignore`, `requirements.txt`, `pyproject.toml`. Si tu dois toucher un fichier de l'autre : préviens-le d'abord.

## Workflow Git
1. Phase 0 commune sur `main` : contrat, stubs `skills/<nom>/SKILL.md`, suppression des fichiers Card A, ce CLAUDE.md.
2. Chacun branche depuis `main`, commits petits et fréquents, push de sa branche.
3. Intégration à deux : merge `feat/content-skills` puis `feat/orchestration` dans `main`, run à froid, corrections.
4. Pas de force-push, pas de commit direct sur `main` après la Phase 0 (sauf intégration).

## Commandes
Environnement Python : `.venv` géré par `uv` (Python ≥ 3.12). Sous Windows, lancer avec `.venv/Scripts/python.exe <script>`. Les scripts chargent `.env` via `load_dotenv()`.

Ordre d'exécution à froid :
```
setup_environment.py          # crée .environment_id
create_specialists.py         # crée .specialist_ids.json
upload_skills.py              # upload + attache les skills (idempotent)
create_coordinator.py         # crée .coordinator_id
stretch_critic_subagent.py    # ajoute le Critic au roster (APRÈS create_coordinator)
run_onboarding.py             # lance le swarm, stream des événements, télécharge le docx
```

## Secrets et fichiers locaux
- `ANTHROPIC_API_KEY` vit dans `.env` (ignoré par git). Ne jamais la committer, ni la coller dans un script, un plan ou un message. `.env.example` sert de modèle.
- Fichiers d'état locaux, **non versionnés** : `.environment_id`, `.specialist_ids.json`, `.coordinator_id`, `.skill_ids.json`, `.last_session_id`, `outputs/`. Chaque dev a donc **ses propres agents** ; les titres de skills sont uniques par workspace (l'upload réutilise l'existant).

## Conventions
- Prompts des agents en anglais (cohérent avec le code existant) ; documentation d'équipe en français.
- Modèles : Opus pour coordinator et Critic, Sonnet pour `recruiter`/`it`/`buddy`, Haiku pour `welcome`. Surveiller les coûts.
- Le **streaming d'événements** de `run_onboarding.py` (`thread_created`, `thread_message_*`) est la démo : ne pas le simplifier.
- Skills : un dossier par skill, `SKILL.md` avec frontmatter `name` + `description`. Branding Wavestone : s'appuyer sur le skill `wavestone-branding` (couleurs, Aptos/Poppins).
- Les données doivent contenir des **pièges volontaires** (buddy surchargé, accès non standard, délai laptop vs date de début) pour que le Critic ait de quoi travailler.

## Risques connus
- Multi-agent est en research preview : vérifier tôt l'accès du workspace.
- API Managed Agents derrière le header beta `managed-agents-2026-04-01`.
- Ne pas renommer un skill après upload (unicité du `display_title`).
