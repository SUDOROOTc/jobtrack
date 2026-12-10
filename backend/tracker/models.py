"""
Modèles de JobTrack (voir docs/PLAN.md §6).

Les règles métier sont imposées par PostgreSQL (CheckConstraint, UniqueConstraint),
pas seulement par Django : la base refuse une donnée invalide, même insérée hors de l'app.
"""

from django.contrib.postgres.fields import ArrayField
from django.db import models
from django.db.models import Q
from django.db.models.functions import Length, Trim
from django.db.models.lookups import GreaterThan
from django.utils import timezone


def non_vide(field: str) -> GreaterThan:
    """Condition SQL : LENGTH(TRIM(field)) > 0 (refuse "" et "   ")."""
    return GreaterThan(Length(Trim(field)), 0)


def choix_valide(
    field: str, choices: type[models.TextChoices], *, vide_autorise: bool = False
) -> Q:
    """Condition SQL : field IN (valeurs autorisées) [OR field = '' si facultatif]."""
    condition = Q(**{f"{field}__in": choices.values})
    if vide_autorise:
        condition |= Q(**{field: ""})
    return condition


# --- Choix ---
# Définis au niveau du module : une `class Meta` imbriquée ne voit pas les noms
# du corps de la classe qui l'entoure (portée Python), donc les contraintes ne
# pourraient pas les utiliser s'ils étaient imbriqués dans le modèle.


class ContractType(models.TextChoices):
    STAGE = "stage", "Stage"
    CDI = "cdi", "CDI"
    CDD = "cdd", "CDD"
    FREELANCE = "freelance", "Freelance"


class WorkMode(models.TextChoices):
    REMOTE = "remote", "Télétravail"
    ONSITE = "onsite", "Sur site"
    HYBRID = "hybrid", "Hybride"


class ApplyChannel(models.TextChoices):
    EMAIL = "email", "E-mail"
    FORM = "form", "Formulaire"
    WHATSAPP = "whatsapp", "WhatsApp"


class ApplicationStatus(models.TextChoices):
    ENVOYEE = "envoyee", "Envoyée"
    RELANCEE = "relancee", "Relancée"
    ENTRETIEN = "entretien", "Entretien"
    TEST = "test", "Test technique"
    OFFRE = "offre", "Offre reçue"
    REFUSEE = "refusee", "Refusée"
    ABANDONNEE = "abandonnee", "Abandonnée"


class EventType(models.TextChoices):
    ENVOI = "envoi", "Envoi"
    RELANCE = "relance", "Relance"
    ENTRETIEN = "entretien", "Entretien"
    TEST = "test", "Test technique"
    REPONSE = "reponse", "Réponse"
    NOTE = "note", "Note"


class DraftKind(models.TextChoices):
    LETTRE = "lettre", "Lettre de motivation"
    MAIL = "mail", "Mail de candidature"


class DraftStatus(models.TextChoices):
    BROUILLON = "brouillon", "Brouillon"
    APPROUVE = "approuve", "Approuvé"
    ENVOYE = "envoye", "Envoyé"


class Offer(models.Model):
    company_name = models.CharField("entreprise", max_length=200)
    company_website = models.URLField("site de l'entreprise", blank=True)
    contact_email = models.EmailField("e-mail de contact", blank=True)
    title = models.CharField("poste", max_length=200)
    offer_url = models.URLField("lien officiel", max_length=500, blank=True)
    source = models.CharField("source", max_length=100, blank=True)  # texte libre
    contract_type = models.CharField(
        "type de contrat", max_length=20, choices=ContractType.choices, blank=True
    )
    work_mode = models.CharField(
        "mode de travail", max_length=20, choices=WorkMode.choices, blank=True
    )
    apply_channel = models.CharField(
        "canal de candidature", max_length=20, choices=ApplyChannel.choices, blank=True
    )
    location = models.CharField("lieu", max_length=200, blank=True)
    deadline = models.DateField("date limite", null=True, blank=True)
    skills = ArrayField(models.CharField(max_length=100), default=list, blank=True)
    raw_text = models.TextField("texte brut de l'offre", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "offre"
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=non_vide("company_name"), name="offer_company_name_non_vide"
            ),
            models.CheckConstraint(condition=non_vide("title"), name="offer_title_non_vide"),
            # Contrainte partielle : unique seulement quand le lien est renseigné.
            models.UniqueConstraint(
                fields=["offer_url"],
                condition=~Q(offer_url=""),
                name="offer_url_unique_si_renseigne",
            ),
            models.CheckConstraint(
                condition=choix_valide("contract_type", ContractType, vide_autorise=True),
                name="offer_contract_type_valide",
            ),
            models.CheckConstraint(
                condition=choix_valide("work_mode", WorkMode, vide_autorise=True),
                name="offer_work_mode_valide",
            ),
            models.CheckConstraint(
                condition=choix_valide("apply_channel", ApplyChannel, vide_autorise=True),
                name="offer_apply_channel_valide",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.title} — {self.company_name}"


class Application(models.Model):
    # OneToOne = clé étrangère + UNIQUE : une seule candidature par offre.
    # PROTECT : impossible de supprimer une offre à laquelle on a postulé.
    offer = models.OneToOneField(Offer, on_delete=models.PROTECT, related_name="application")
    status = models.CharField(
        "statut",
        max_length=20,
        choices=ApplicationStatus.choices,
        default=ApplicationStatus.ENVOYEE,
    )
    applied_at = models.DateField("date de candidature")  # NOT NULL
    cv_version = models.CharField("version du CV", max_length=100, blank=True)
    notes = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "candidature"
        ordering = ["-applied_at"]
        constraints = [
            models.CheckConstraint(
                condition=choix_valide("status", ApplicationStatus),
                name="application_status_valide",
            ),
        ]

    def __str__(self) -> str:
        return f"Candidature {self.offer} ({self.get_status_display()})"


class Event(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="events")
    type = models.CharField("type", max_length=20, choices=EventType.choices)
    occurred_at = models.DateTimeField("date", default=timezone.now)
    notes = models.TextField(blank=True)

    class Meta:
        verbose_name = "événement"
        ordering = ["-occurred_at"]
        constraints = [
            models.CheckConstraint(
                condition=choix_valide("type", EventType), name="event_type_valide"
            ),
        ]

    def __str__(self) -> str:
        return f"{self.get_type_display()} — {self.occurred_at:%d/%m/%Y}"


class Draft(models.Model):
    offer = models.ForeignKey(Offer, on_delete=models.CASCADE, related_name="drafts")
    kind = models.CharField("type", max_length=20, choices=DraftKind.choices)
    subject = models.CharField("objet", max_length=200, blank=True)
    body = models.TextField("contenu")
    status = models.CharField(
        "statut", max_length=20, choices=DraftStatus.choices, default=DraftStatus.BROUILLON
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "brouillon"
        ordering = ["-updated_at"]
        constraints = [
            models.CheckConstraint(
                condition=choix_valide("kind", DraftKind), name="draft_kind_valide"
            ),
            models.CheckConstraint(
                condition=choix_valide("status", DraftStatus), name="draft_status_valide"
            ),
            # Contrainte partielle : un seul brouillon approuvé par (offre, type).
            models.UniqueConstraint(
                fields=["offer", "kind"],
                condition=Q(status="approuve"),
                name="draft_un_seul_approuve_par_offre_et_type",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.get_kind_display()} — {self.offer} ({self.get_status_display()})"


class Profile(models.Model):
    full_name = models.CharField("nom complet", max_length=200, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField("téléphone", max_length=30, blank=True)
    summary = models.TextField("résumé", blank=True)
    skills = ArrayField(models.CharField(max_length=100), default=list, blank=True)
    github_url = models.URLField(blank=True)
    portfolio_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    cv_file = models.FileField("CV", upload_to="cv/", blank=True)

    class Meta:
        verbose_name = "profil"
        constraints = [
            # Mono-utilisateur : une seule ligne possible, celle d'id 1.
            models.CheckConstraint(condition=Q(id=1), name="profile_ligne_unique"),
        ]

    def __str__(self) -> str:
        return self.full_name or "Profil"

    @classmethod
    def load(cls) -> "Profile":
        """Renvoie l'unique profil (le crée vide au premier appel)."""
        profile, _ = cls.objects.get_or_create(pk=1)
        return profile
