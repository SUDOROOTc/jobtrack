# JobTrack — Plan du projet

> App de suivi de candidatures (React + TypeScript / Django / PostgreSQL) avec un serveur MCP qui permet à une IA (Claude, Cline…) d'ajouter des offres, de lire mon profil et de rédiger lettres et mails.
> Projet vitrine pour la candidature au stage **Développeur(euse) junior chez Sixoria** (date limite : 15/12/2026).

---

## 1. Objectif

- **Problème** : mes candidatures sont éparpillées (statuts WhatsApp, LinkedIn, mails, formulaires, katas). Je ne sais plus ce que j'ai envoyé, à qui, ni quand relancer.
- **Solution** : centraliser les offres et les candidatures, suivre leur avancement, et laisser une IA faire la saisie et la rédaction via MCP.
- **But secondaire** : démontrer les compétences demandées par l'offre Sixoria.

---

## 2. Ce que l'offre Sixoria évalue (et où le montrer)

| Ce qu'ils écrivent | Comment le montrer dans le repo |
|---|---|
| Développer des écrans et fonctionnalités | React + TS `strict`, pas de `any`, types partagés, états de chargement et d'erreur, formulaires validés |
| Base de données (migrations, tests SQL) | Migrations propres, contraintes PostgreSQL (CHECK, UNIQUE partiel), tests sur PostgreSQL (pas SQLite) |
| Relire et fusionner des PR | Branches `feature/*`, PR avec description, `main` protégée, CI verte |
| Tester et documenter | pytest + Vitest, README complet, `.env.example`, doc de l'API |
| Rigueur, autonomie, confidentialité | Aucun secret dans le repo, clés dans `.env` et dans les secrets GitHub/Heroku |

**Ordre de priorité** : 1. React+TS → 2. PostgreSQL → 3. Workflow Git → 4. Tests + README → 5. MCP → 6. Lettre/mail puis envoi.
Le MCP est un **bonus** : il ne doit pas manger le temps du front.

---

## 3. Fonctionnalités

### V1 (2 jours)
- **Offres** : CRUD, lien officiel, entreprise, deadline, compétences, texte brut de l'offre — ajout **manuel dans l'app** (formulaire) **ou via l'IA** (MCP), les deux passent par la même API et les mêmes validations
- **Candidatures** : créées quand je postule, avec un statut et une timeline d'événements
- **Dashboard** : deadlines proches, relances à faire, compteurs par statut
- **Serveur MCP** : ajout et lecture des offres, suivi, profil, brouillons
- **Brouillons** de lettre et de mail (rédigés par l'IA, relus et approuvés dans l'app)

### V2 (+1 jour)
- **Envoi de la candidature par mail** avec le CV en pièce jointe, **déclenché uniquement depuis l'app** après mon approbation

### Plus tard
- Support ChatGPT (nécessite une offre payante + OAuth)
- Vue kanban, contacts recruteurs, stats des compétences les plus demandées

---

## 4. Architecture

```
Client IA (Claude / Cline) ──MCP──▶ Serveur MCP (TypeScript)
                                         │ HTTP + X-API-Key
Front React + TS ───────────────────▶ API Django REST ──▶ PostgreSQL
                                         │
                                         └──▶ Gmail SMTP (V2)
```

### Déploiement

| Composant | Hébergement | Coût |
|---|---|---|
| Front React + TS | Vercel | Gratuit |
| API Django | Heroku Eco (crédit GitHub Student Pack) | Pool Eco 5 $/mois |
| Serveur MCP (TS) | Heroku Eco (même pool d'heures) | Inclus |
| PostgreSQL | Supabase Free (**Session pooler**, IPv4) | Gratuit |
| Envoi de mails (V2) | Gmail SMTP, port 587 + mot de passe d'application | Gratuit |

**Total : 5 $/mois, couvert par le crédit Heroku de 13 $.**

### Points techniques retenus
- **Render bloque le SMTP** sur son offre gratuite → Heroku, qui ne bloque que le port 25.
- **Supabase** : utiliser la chaîne **Session pooler** (Heroku est en IPv4, la connexion directe est en IPv6). `sslmode=require`.
- **Mise en pause de Supabase** après 1 semaine d'inactivité → workflow GitHub Actions qui fait `SELECT 1` tous les 3 jours.
- **Dynos Eco** : mise en veille après inactivité (quelques secondes au réveil), acceptable.
- **En local** : PostgreSQL et Mailpit dans Docker. Jamais de dev ni de tests sur la base de prod.

### Sécurité
- **API protégée pour tous les clients** :
  - Serveur MCP → header `X-API-Key`
  - Front → connexion (token DRF) : l'app est publique sur Internet et contient mes données, elle ne doit pas être ouverte
- Secrets dans `.env` (local), Heroku config vars (prod), GitHub Secrets (CI). `.env` dans `.gitignore`.

---

## 5. Stack

| Couche | Choix |
|---|---|
| Front | Vite + React + TypeScript (strict), React Router, client API typé |
| Back | Django 5 + Django REST Framework, `django-environ` |
| Base | PostgreSQL 16 (Docker en local, Supabase en prod) |
| MCP | SDK MCP officiel TypeScript, transport Streamable HTTP |
| Tests | pytest + pytest-django (back), Vitest + Testing Library (front) |
| CI | GitHub Actions (lint + tests avec un service PostgreSQL) |
| Mails | `django.core.mail` (console/Mailpit en dev, Gmail SMTP en prod) |

---

## 6. Conception des données

### Diagramme entité-relation

```mermaid
erDiagram
    OFFER ||--o| APPLICATION : "donne lieu à"
    OFFER ||--o{ DRAFT : "a pour brouillons"
    APPLICATION ||--o{ EVENT : "a pour étapes"

    PROFILE {
        int id PK "CHECK id = 1"
        string full_name
        string email
        string phone
        text summary
        text_array skills
        string github_url
        string portfolio_url
        string linkedin_url
        file cv_file
    }
    OFFER {
        int id PK
        string company_name "NOT NULL, non vide"
        string company_website
        string contact_email
        string title "NOT NULL, non vide"
        string offer_url UK "lien officiel, unique si renseigné"
        string source "texte libre"
        string contract_type "stage|cdi|cdd|freelance"
        string work_mode "remote|onsite|hybrid"
        string apply_channel "email|form|whatsapp"
        string location
        date deadline
        text_array skills
        text raw_text "texte brut de l'offre"
        datetime created_at
        datetime updated_at
    }
    APPLICATION {
        int id PK
        int offer_id FK,UK "1 candidature par offre"
        string status "envoyee|relancee|entretien|test|offre|refusee|abandonnee"
        date applied_at "NOT NULL"
        string cv_version
        text notes
        datetime updated_at
    }
    EVENT {
        int id PK
        int application_id FK
        string type "envoi|relance|entretien|test|reponse|note"
        datetime occurred_at
        text notes
    }
    DRAFT {
        int id PK
        int offer_id FK
        string kind "lettre|mail"
        string subject
        text body
        string status "brouillon|approuve|envoye"
        datetime created_at
        datetime updated_at
    }
```

### Valeurs contrôlées
Stockées en `varchar`, avec des `TextChoices` côté Django **et** une `CheckConstraint` côté PostgreSQL. Pas de type `ENUM` natif (pénible à faire évoluer dans les migrations).

| Champ | Valeurs |
|---|---|
| `offer.contract_type` | stage, cdi, cdd, freelance |
| `offer.work_mode` | remote, onsite, hybrid |
| `offer.apply_channel` | email, form, whatsapp |
| `application.status` | envoyee, relancee, entretien, test, offre, refusee, abandonnee |
| `event.type` | envoi, relance, entretien, test, reponse, note |
| `draft.kind` | lettre, mail |
| `draft.status` | brouillon, approuve, envoye |

`offer.source` est en **texte libre** (WhatsApp, LinkedIn, un ami, Telegram…).

### Contraintes PostgreSQL

| Table | Contrainte | Pourquoi |
|---|---|---|
| Toutes | `CheckConstraint` sur chaque champ à choix | La base refuse une valeur invalide, même en dehors de Django |
| Offer | `company_name` et `title` non vides | Pas d'offre sans entreprise ni poste |
| Offer | `offer_url` unique quand il est renseigné (**contrainte partielle**) | Empêche l'IA d'ajouter deux fois la même offre |
| Application | `offer_id` unique | Une seule candidature par offre |
| Application | `applied_at` NOT NULL | Une candidature existe = j'ai postulé |
| Draft | Un seul brouillon `approuve` par (offre, type) (**contrainte partielle**) | Pas d'ambiguïté sur la version à envoyer |
| Profile | `id = 1` | Une seule ligne de profil |

`deadline` dans le passé : vérifié dans le serializer (`now()` n'est pas autorisé dans une CHECK).

### Règles calculées (non stockées)
- **À postuler** : offre sans candidature
- **Deadline proche** : offre sans candidature, `deadline` dans les 7 jours
- **À relancer** : candidature `envoyee` ou `relancee`, dont le dernier événement date de plus de 7 jours

### Décisions de conception
- **Pas de table `Company`** : l'entreprise est un champ de l'offre (on postule rarement deux fois à la même). Extraction possible plus tard avec une migration de données.
- **Offre ≠ candidature** : une offre peut exister sans candidature.
- **Brouillons liés à l'offre** : la lettre s'écrit avant de postuler.
- **Compétences en `ArrayField`** : simple, sans table de jointure.
- **Mono-utilisateur** : une seule ligne `Profile`.

---

## 7. API REST (prévisionnelle)

| Méthode | Endpoint | Rôle |
|---|---|---|
| GET/POST | `/api/offers/` | Lister (filtres) / créer |
| GET/PATCH/DELETE | `/api/offers/{id}/` | Détail / modifier / supprimer |
| POST | `/api/offers/{id}/apply/` | Créer la candidature (+ événement `envoi`) |
| POST | `/api/offers/{id}/send/` | **V2** — envoyer le mail + CV |
| GET/PATCH | `/api/applications/{id}/` | Détail / changer le statut |
| GET/POST | `/api/applications/{id}/events/` | Timeline |
| GET/POST/PATCH | `/api/drafts/` | Brouillons |
| GET/PATCH | `/api/profile/` | Mon profil |
| GET | `/api/dashboard/` | Deadlines proches, relances, compteurs |
| GET | `/api/health/` | Santé du service (déploiement) |

---

## 8. Serveur MCP

| Outil | Rôle | `readOnlyHint` |
|---|---|---|
| `add_offer` | Ajouter une offre (avec le lien officiel) | non |
| `list_offers` | Lister les offres de ma base (filtres) | oui |
| `get_offer` | Détail d'une offre | oui |
| `create_application` | Marquer une offre comme postulée | non |
| `update_application_status` | Faire avancer le statut | non |
| `add_event` | Ajouter un événement à la timeline | non |
| `get_followups` | Deadlines proches + relances à faire | oui |
| `get_my_profile` | Mon CV, compétences, projets, liens | oui |
| `save_draft` | Enregistrer une lettre ou un mail | non |

- **Pas d'outil d'envoi** : une IA n'envoie jamais de mail à une entreprise. L'envoi se fait dans l'app, sur mon clic.
- **Recherche de nouvelles offres** : faite par l'IA avec ses propres outils web, puis `add_offer`. Rien de spécial à coder.
- **Clients MCP** : Claude (un connecteur personnalisé inclus en Free, clé API en header), Cline dans VS Code (tests en local). ChatGPT plus tard (offre payante + OAuth).

---

## 9. Diagrammes de séquence

### 9.1 Ajouter une offre via l'IA

```mermaid
sequenceDiagram
    actor U as Utilisateur
    participant IA as Client IA (Claude / Cline)
    participant MCP as Serveur MCP (TS)
    participant API as API Django
    participant DB as PostgreSQL

    U->>IA: Colle le texte de l'offre + "ajoute à JobTrack"
    IA->>IA: Extrait entreprise, poste, lien, deadline, compétences...
    IA->>MCP: add_offer({company_name, title, offer_url, ...})
    MCP->>API: POST /api/offers/ (header X-API-Key)
    API->>API: Valide (serializer : choix, deadline pas passée)
    API->>DB: INSERT INTO offer
    alt offer_url déjà existant
        DB-->>API: Violation contrainte unique
        API-->>MCP: 409 Conflict
        MCP-->>IA: "Offre déjà enregistrée (id=12)"
    else OK
        DB-->>API: Offre créée
        API-->>MCP: 201 {id, ...}
        MCP-->>IA: Offre ajoutée
    end
    IA-->>U: Confirmation + résumé de l'offre
```

### 9.2 Rédiger et approuver la lettre

```mermaid
sequenceDiagram
    actor U as Utilisateur
    participant IA as Client IA
    participant MCP as Serveur MCP
    participant API as API Django
    participant DB as PostgreSQL
    participant F as Front React

    U->>IA: "Rédige ma lettre pour l'offre Sixoria"
    IA->>MCP: get_offer(id) [lecture seule]
    MCP->>API: GET /api/offers/{id}/
    API-->>MCP: Détail de l'offre
    IA->>MCP: get_my_profile() [lecture seule]
    MCP->>API: GET /api/profile/
    API-->>MCP: Profil (compétences, projets, liens)
    IA->>IA: Rédige la lettre + le mail
    IA->>MCP: save_draft({offer_id, kind, subject, body})
    MCP->>API: POST /api/drafts/
    API->>DB: INSERT draft (status = brouillon)
    IA-->>U: "Brouillons enregistrés, à relire dans JobTrack"

    U->>F: Ouvre l'offre, relit, corrige
    F->>API: PATCH /api/drafts/{id}/ {body, status: approuve}
    API->>DB: UPDATE draft
    alt déjà un brouillon approuvé du même type
        DB-->>API: Violation contrainte partielle
        API-->>F: 409 → "Désapprouve l'autre version d'abord"
    else OK
        API-->>F: 200 Brouillon approuvé
    end
```

### 9.3 Envoyer la candidature (V2)

```mermaid
sequenceDiagram
    actor U as Utilisateur
    participant F as Front React
    participant API as API Django
    participant SMTP as Gmail SMTP
    participant DB as PostgreSQL

    U->>F: Clique "Envoyer la candidature"
    F->>API: POST /api/offers/{id}/send/
    API->>DB: Récupère mail + lettre approuvés, CV, contact_email
    alt pas de brouillon approuvé ou pas de contact_email
        API-->>F: 400 "Il manque..."
    else OK
        API->>SMTP: Envoie le mail (lettre + CV en PJ)
        SMTP-->>API: Envoyé
        API->>DB: TRANSACTION
        Note over API,DB: INSERT application (envoyee)<br/>INSERT event (envoi)<br/>UPDATE drafts → envoye
        API-->>F: 201 Candidature envoyée
    end
```

**Ordre retenu** : le mail part d'abord, puis l'écriture en base dans une transaction. Si le SMTP échoue, rien ne change en base.

---

## 10. Envoi de mails

- **Outil** : `django.core.mail` (`EmailMessage` + `attach_file` pour le CV). Pas de librairie externe.
- **Dev** : backend console ou **Mailpit** (Docker) → aucun vrai mail ne part.
- **Prod** : Gmail SMTP `smtp.gmail.com:587` + TLS + **mot de passe d'application** (validation en 2 étapes requise). Les mails partent de ma vraie adresse et apparaissent dans « Envoyés ».
- **Avant de coder l'envoi** : tester le port depuis Heroku → `heroku run "nc -zv smtp.gmail.com 587" -a <app>`
- **Plan B** si le port est bloqué : `django-anymail` + API HTTPS (Brevo avec mon domaine, ou API Gmail). Le code ne change pas, seul `EMAIL_BACKEND` change.

---

## 11. Structure du repo

```
jobtrack/
├── backend/                 # Django + DRF
│   ├── config/              # settings, urls
│   ├── tracker/             # modèles, serializers, vues, services
│   ├── tests/
│   └── requirements.txt
├── frontend/                # Vite + React + TS
│   └── src/
│       ├── api/             # client API typé
│       ├── types/           # types partagés
│       ├── pages/
│       └── components/
├── mcp-server/              # Serveur MCP (TypeScript)
├── docs/
│   └── conception.md
├── .github/workflows/
│   ├── ci.yml
│   └── keep-supabase-alive.yml
├── docker-compose.yml       # PostgreSQL + Mailpit
├── .env.example
└── README.md
```

### Workflow Supabase keep-alive

```yaml
name: Keep Supabase alive
on:
  schedule:
    - cron: "0 6 */3 * *"   # tous les 3 jours à 6h UTC
  workflow_dispatch:
jobs:
  ping:
    runs-on: ubuntu-latest
    steps:
      - run: psql "$DATABASE_URL" -c "SELECT 1;"
        env:
          DATABASE_URL: ${{ secrets.SUPABASE_DATABASE_URL }}
```

GitHub désactive les workflows planifiés après 60 jours sans activité sur le repo → réactiver depuis l'onglet Actions si besoin.

---

## 12. Façon de travailler

### Principe : le projet avance vite, j'apprends à côté sans le bloquer
- **Chemin critique = Claude** : Claude code toutes les PR. Le projet ne m'attend jamais.
- **Moi = pilote + reviewer** : je tape toutes les commandes dans VS Code, je relis et je merge chaque PR.
- **Apprentissage = exercices courts hors chemin critique** : 1 à 3 exercices de 10–20 min par PR, tirés du code du projet. Claude passe à la PR suivante sans attendre que je les finisse.
- Un exercice réussi (un test, un petit composant) est **mergé en bonus** dans le projet.

### La boucle pour chaque PR

| Étape | Qui | Durée | Contenu |
|---|---|---|---|
| 1. Brief | Claude | 5 min | Objectif de la PR + **le concept clé** à comprendre |
| 2. Commandes | Moi | — | Je tape les commandes (install, migrations, git) pendant que Claude code |
| 3. Review | Moi | 10 min | Checklist ci-dessous + **au moins 2 commentaires ou questions** sur la PR, puis merge |
| 4. Exercices | Moi | 10–20 min | 1 à 3 exercices dans le contexte de la PR (en parallèle de la PR suivante) |
| 5. Casse-le | Moi | 5 min | Je casse volontairement un point et j'observe l'erreur (test rouge, erreur TS, erreur SQL) |
| 6. Explique | Moi | 5 min | Résumé en 3 phrases + 1 question d'entretien posée par Claude |
| 7. Journal | Moi | 2 min | Une ligne dans `LEARNING.md` : concept, erreur rencontrée, solution |

**Échelle d'indices pour les exercices** : 1) le concept à utiliser → 2) la fonction ou l'API exacte → 3) un bout de code. Je demande l'indice suivant seulement si besoin. **Règle des 30 min** : au-delà, Claude donne la solution et je l'explique.

### Checklist de review
- [ ] Les types sont précis (pas de `any`, nullabilité gérée) ?
- [ ] Les cas d'erreur sont gérés (chargement, 404, 409) ?
- [ ] Il y a des tests, et ils passent ?
- [ ] Aucun secret ni code mort ?
- [ ] Je sais expliquer chaque fichier modifié ?

### Exercices prévus (exemples)

| PR | Exercice |
|---|---|
| #1 Setup | Expliquer chaque option `strict` de `tsconfig.json` et chaque service du `docker-compose.yml` |
| #2 Modèles | Lire le SQL généré (`sqlmigrate`) · écrire le test qui vérifie qu'un statut invalide lève `IntegrityError` |
| #3 API | Écrire en SQL brut la requête « à relancer » et la comparer à la requête ORM · tester le 409 sur une offre en double |
| #4 Types + client API | Écrire `type Status` + `statusLabel(status)` avec un `switch` exhaustif (`never`) · typer `fetchJson<T>()` |
| #5 Liste + dashboard | Créer un composant `StatusBadge` avec des props typées · un custom hook `useDashboard()` |
| #6 Fiche + timeline | Ajouter un filtre par statut sur la liste |
| #7 MCP | Écrire l'outil `get_followups` (lecture seule) |
| Git | Résoudre un conflit de merge provoqué exprès |

### Compétences : où mettre mon temps

**🔴 À maîtriser (≈ 80 % du temps d'apprentissage) — c'est là que je serai évalué**

| Compétence | Ce que je dois savoir faire seul | Part |
|---|---|---|
| **TypeScript** | Types/interfaces, union types, optionnels et `null`, narrowing, generics (`fetchJson<T>()`), typer props/state/événements, lire une erreur du compilateur | 25 % |
| **React** | Composants/props, `useState`/`useEffect`, chargement de données avec loading/error, formulaires contrôlés, custom hook, React Router | 25 % |
| **PostgreSQL / SQL** | Contraintes (CHECK, UNIQUE partiel), lire le SQL généré, migrations réversibles, requête « à relancer » en SQL brut | 15 % |
| **Git en équipe** | Branches, PR, commenter/demander des changements, squash vs merge, résoudre un conflit | 15 % |

**🟡 À comprendre (≈ 15 %)** : structure des tests (pytest, Vitest), CI GitHub Actions, vue d'ensemble du serveur MCP, viewsets DRF.

**⚪ À déléguer (≈ 5 %)** : config Docker, déploiement Heroku/Vercel, plomberie du SDK MCP, CSS poussé. Savoir *ce que ça fait*, pas l'écrire.

**On évite exprès** : Redux, TanStack Query, librairies de composants lourdes, OAuth. L'offre demande les bases.

---

## 13. Planning

| Jour | Matin | Après-midi | Soir |
|---|---|---|---|
| **J1** | PR #1 setup · PR #2 modèles + migrations | PR #3 API · PR #4 types TS + client API | Exercices #1 à #4 |
| **J2** | PR #5 liste + dashboard · PR #6 fiche + timeline | PR #7 MCP + test dans Claude · PR #8 tests + CI | Déploiement · README + GIF de démo (moi) |

Toutes les PR sont codées par Claude, relues et mergées par moi. Les exercices tournent en parallèle sans bloquer.
| **J3** | Candidature Sixoria **avec JobTrack** : ajout de l'offre via Claude, lettre générée, suivi dans l'app | | |

**J3 au plus tard le 14/12.** V2 (envoi de mails) après la candidature.

---

## 14. Points encore ouverts
- [ ] Vérifier qu'il n'y a pas déjà 2 projets Supabase actifs
- [ ] Vérifier ce qui consomme déjà le crédit Heroku (`heroku apps`, `heroku addons`)
- [ ] Déploiement d'un monorepo sur Heroku (2 apps depuis des sous-dossiers) : à régler au moment du déploiement
- [ ] Tester le port 587 depuis Heroku avant de coder la V2

---

## Liens utiles
- Offre Sixoria : contact@sixoria.cm — objet « Candidature – Développeur(euse) junior »
- Heroku pour GitHub Students : https://help.heroku.com/Z3RHNRHD/how-does-the-github-student-developer-pack-work
- Heroku, port 25 bloqué : https://devcenter.heroku.com/changelog-items/2198
- Supabase, chaînes de connexion : https://supabase.com/docs/reference/postgres/connection-strings
- Supabase, mise en pause : https://supabase.com/docs/guides/platform/free-plan-pausing
- Claude, connecteurs personnalisés : https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp
- ChatGPT, serveur MCP personnalisé : https://developers.openai.com/api/docs/guides/developer-mode
