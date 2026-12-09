# Plan Dev B — Orchestration, fan-out parallèle & Critic

**Branche :** `feat/orchestration`
**Scénario :** Card C — Hire-to-Onboard (coordinator « Onboarding Lead » + 4 specialists → *day-1 readiness pack* .docx)
**Budget :** ~80 min (+ ~25 min d'intégration avec Dev A)
**Stretch portés :** S4 (fan-out parallèle) et S2 (Critic)

## Mission
Réécrire toute la couche **agents** pour la Card C : specialists, coordinator, runner avec streaming d'événements (c'est la démo), et sous-agent Critic. Dev A fournit le contenu (données + skills).

## Fichiers que tu possèdes (ne touche à rien d'autre)
- `create_specialists.py`
- `create_coordinator.py`
- `run_deal_desk.py` → à renommer `run_onboarding.py`
- `stretch_critic_subagent.py`
- `setup_environment.py`

## Contrat commun (figé en Phase 0, ne pas changer sans prévenir Dev A)
| Specialist (clé) | Rôle | Skill attaché par Dev A |
|---|---|---|
| `recruiter` | Offre, références, pièces admin | `offer-checklist` |
| `it` | Laptop, comptes, licences | `it-provisioning` |
| `buddy` | Choix du buddy | `buddy-matching` |
| `welcome` | Contenu d'accueil personnalisé | `welcome-voice` |
| `critic` (stretch) | Relecture adverse du pack | — |

Entrées : `synthetic-data/new-hire-profile.md`, `employees.json`, `it-catalog.md`.
Livrable : `outputs/day1-readiness-pack.docx`.

---

## Phase B0 — Setup (5 min)
- [ ] `git checkout -b feat/orchestration` depuis `main` (après le commit Phase 0).
- [ ] Vérifier `.env` et que `setup_environment.py` donne un `.environment_id`.

## Phase B1 — Specialists (20 min)
- [ ] Réécrire `SPECIALISTS` dans `create_specialists.py` : 4 entrées avec les clés du contrat.
- [ ] Prompts étroits, chacun avec : entrées reçues, skill à utiliser, format de sortie structuré, longueur max (~300 mots).
- [ ] Modèles : Sonnet pour `recruiter`, `it`, `buddy` ; Haiku pour `welcome`.
- [ ] Lancer le script, vérifier `.specialist_ids.json` (4 entrées).

## Phase B2 — Coordinator + S4 fan-out (20 min)
- [ ] Réécrire `COORDINATOR_SYSTEM` dans `create_coordinator.py` : rôle « Onboarding Lead », roster Card C, structure du pack (statut offre, kit IT, buddy, welcome, risques/actions J-1).
- [ ] **S4 :** instruction explicite *« Delegate to all four specialists in a SINGLE message — do not wait between them »*.
- [ ] Sortie : docx via le skill docx, nommé `day1-readiness-pack.docx`, branding Wavestone si le skill est dispo.
- [ ] Adapter `name`, `metadata` ; lancer et vérifier `.coordinator_id`.

## Phase B3 — Runner (15 min)
- [ ] Renommer `run_deal_desk.py` → `run_onboarding.py` (`git mv`).
- [ ] Remplacer `RFP_PATH`/`SUPPORTING_FILES` par `new-hire-profile.md` + `employees.json` + `it-catalog.md`.
- [ ] Adapter titre de session, `user_message` (processus d'onboarding, délégation parallèle) et textes d'aide.
- [ ] **Garder tel quel** le streaming d'événements (`thread_created`, `thread_message_*`) : c'est le cœur de la démo.
- [ ] Tester avec les stubs de skills de la Phase 0 : un run complet doit déjà produire un docx.

## Phase B4 — S2 Critic (25 min)
- [ ] Adapter `CRITIC_SYSTEM` dans `stretch_critic_subagent.py` au pack d'onboarding (verdict `SHIP IT` / `REVISE` / `STOP`, 5 problèmes max : buddy surchargé, accès non conforme, délai laptop vs date de début, etc.).
- [ ] S'assurer que le script ajoute `critic` au roster **et** met à jour le prompt du coordinator pour qu'il consulte le Critic avant de finaliser (voir la suite du fichier au-delà des 80 premières lignes).
- [ ] Définir le comportement sur `REVISE` : le coordinator corrige puis finalise ; sur `STOP` : il l'indique dans le pack.
- [ ] Lancer un run complet et vérifier que le verdict apparaît dans le flux d'événements.

## Phase B5 — Intégration (avec Dev A, ~25 min)
- [ ] Merge `feat/content-skills` puis `feat/orchestration` dans `main`.
- [ ] Run à froid : `setup_environment` → `create_specialists` → `upload_skills` → `create_coordinator` → `stretch_critic_subagent` → `run_onboarding`.
- [ ] Vérifier que les 4 `[thread spawned]` apparaissent quasi simultanément et que le Critic relève les pièges de Dev A.
- [ ] Répétition de la démo (2 min) : écran 1 flux d'événements, écran 2 docx.

## Critères de réussite
- 4 threads lancés en parallèle dans un même tour du coordinator.
- Le Critic est consulté avant la finalisation et son verdict est visible.
- `outputs/day1-readiness-pack.docx` généré sans intervention manuelle.

## Risques
- Multi-agent en research preview : vérifier tôt l'accès du workspace.
- `stretch_critic_subagent.py` modifie le coordinator existant : l'exécuter **après** `create_coordinator.py`.
- Ne pas changer les clés du contrat sans prévenir Dev A (`upload_skills.py` en dépend).
- Surveiller les coûts : le coordinator et le Critic tournent sur Opus.
