# Plan Dev A — Contenu métier, skills & livrable

**Branche :** `feat/content-skills`
**Scénario :** Card C — Hire-to-Onboard (coordinator « Onboarding Lead » + 4 specialists → *day-1 readiness pack* .docx)
**Budget :** ~80 min (+ ~25 min d'intégration avec Dev B)

## Mission
Fournir tout le **contenu** dont le swarm a besoin : données synthétiques, 4 skills, upload/rattachement des skills, branding Wavestone du livrable. Dev B s'occupe de l'orchestration (agents, prompts, runner, Critic).

## Fichiers que tu possèdes (ne touche à rien d'autre)
- `synthetic-data/*`
- `skills/*`
- `upload_skills.py`
- `download_deliverable.py`
- `README.md`, `scenario-cards.md`

## Contrat commun (figé en Phase 0, ne pas changer sans prévenir Dev B)
| Specialist (clé) | Skill (nom de dossier) |
|---|---|
| `recruiter` | `offer-checklist` |
| `it` | `it-provisioning` |
| `buddy` | `buddy-matching` |
| `welcome` | `welcome-voice` (porte aussi la voix + branding Wavestone) |

Fichiers de données : `synthetic-data/new-hire-profile.md`, `synthetic-data/employees.json`, `synthetic-data/it-catalog.md`.
Livrable attendu : `outputs/day1-readiness-pack.docx`.

---

## Phase A0 — Setup (5 min)
- [ ] `git checkout -b feat/content-skills` depuis `main` (après le commit Phase 0).
- [ ] Vérifier que `.env` contient ta clé et que `.venv/Scripts/python.exe setup_environment.py` fonctionne.

## Phase A1 — Données synthétiques (20 min)
- [ ] `new-hire-profile.md` : nom fictif, poste, équipe, séniorité, date de début, site, manager, besoins d'accès (dont **un accès sensible/non standard**).
- [ ] `employees.json` : ~8 collaborateurs (équipe, séniorité, site, centres d'intérêt, nombre de mentorés actuels).
- [ ] `it-catalog.md` : matériel, comptes et licences par rôle, délais de livraison.
- [ ] **Pièges volontaires** (pour que le Critic ait de quoi travailler) : un buddy idéal mais déjà surchargé, un accès incompatible avec la politique standard, une date de début trop proche du délai de livraison du laptop.

## Phase A2 — Les 4 skills (30 min)
Format : `skills/<nom>/SKILL.md` avec frontmatter `name` + `description`, puis règles précises (voir les skills existants pour le style).
- [ ] `offer-checklist` : étapes offre signée, références, pièces administratives, statut à reporter.
- [ ] `it-provisioning` : matrice rôle → matériel/comptes/licences, délais, règle sur les accès sensibles.
- [ ] `buddy-matching` : critères (hors ligne managériale, séniorité proche, même site si possible, charge max de mentorés), format de sortie avec 1er choix + 1 alternative.
- [ ] `welcome-voice` : ton d'accueil + charte **Wavestone** (couleurs, Aptos/Poppins) — s'appuyer sur le skill `wavestone-branding` pour les valeurs exactes.
- [ ] Supprimer les anciens skills Card A (`pricing-playbook`, `legal-checklist`, `competitive-intel`) s'ils ne l'ont pas déjà été en Phase 0.

## Phase A3 — Upload & rattachement (15 min)
- [ ] Adapter `SKILL_TO_SPECIALIST` dans `upload_skills.py` aux 4 paires du contrat.
- [ ] Pour tester : lancer `create_specialists.py` en local (version de Dev B ou stub) pour générer `.specialist_ids.json`, puis `python upload_skills.py`.
- [ ] Relancer une 2ᵉ fois : doit réutiliser les skills existants (idempotence) sans erreur.

## Phase A4 — Livrable & doc (10-15 min)
- [ ] Vérifier `download_deliverable.py` pour récupérer `day1-readiness-pack.docx`.
- [ ] Mettre à jour `README.md` : scénario C, arbre de fichiers, étapes de run.
- [ ] Commits propres, push de la branche, signaler à Dev B.

## Phase A5 — Intégration (avec Dev B, ~25 min)
- [ ] Merge `feat/content-skills` puis `feat/orchestration` dans `main`.
- [ ] Run à froid de bout en bout, corriger les écarts de noms/chemins, vérifier le branding du .docx.
- [ ] Répétition de la démo (2 min).

## Critères de réussite
- Les 4 skills sont uploadés et attachés au bon specialist.
- Les données contiennent au moins 2 pièges détectables.
- Le .docx final est lisible, brandé Wavestone et couvre offre, IT, buddy, welcome.

## Risques
- Titres de skills uniques par workspace : ne pas renommer après upload.
- Ne pas modifier les clés/noms du contrat sans prévenir Dev B.
