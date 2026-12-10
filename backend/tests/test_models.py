"""
Tests des contraintes PostgreSQL des modèles.

On utilise objects.create(), qui n'appelle PAS la validation Django (full_clean) :
c'est donc bien la base de données qui refuse la ligne, via IntegrityError.

transaction.atomic() est nécessaire : après une erreur SQL, PostgreSQL bloque la
transaction en cours. Le bloc atomic crée un point de sauvegarde qu'on annule.
"""

from datetime import date

import pytest
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError

from tracker.models import Application, Draft, Offer, Profile

pytestmark = pytest.mark.django_db


def make_offer(**kwargs) -> Offer:
    data = {"company_name": "Sixoria", "title": "Développeur junior"} | kwargs
    return Offer.objects.create(**data)


# --- Offer ---


@pytest.mark.parametrize("valeur", ["", "   "])
def test_offer_refuse_un_nom_d_entreprise_vide(valeur):
    with pytest.raises(IntegrityError), transaction.atomic():
        make_offer(company_name=valeur)


def test_offer_refuse_deux_fois_le_meme_lien():
    make_offer(offer_url="https://sixoria.cm/offres/1")

    with pytest.raises(IntegrityError), transaction.atomic():
        make_offer(offer_url="https://sixoria.cm/offres/1")


def test_offer_accepte_plusieurs_offres_sans_lien():
    make_offer(offer_url="")
    make_offer(offer_url="")

    assert Offer.objects.count() == 2


def test_offer_refuse_un_type_de_contrat_inconnu():
    with pytest.raises(IntegrityError), transaction.atomic():
        make_offer(contract_type="alternance")


# --- Application ---


def test_une_seule_candidature_par_offre():
    offer = make_offer()
    Application.objects.create(offer=offer, applied_at=date(2026, 12, 10))

    with pytest.raises(IntegrityError), transaction.atomic():
        Application.objects.create(offer=offer, applied_at=date(2026, 12, 11))


def test_impossible_de_supprimer_une_offre_avec_candidature():
    offer = make_offer()
    Application.objects.create(offer=offer, applied_at=date(2026, 12, 10))

    with pytest.raises(ProtectedError):
        offer.delete()


# --- Draft ---


def test_un_seul_brouillon_approuve_par_offre_et_type():
    offer = make_offer()
    Draft.objects.create(offer=offer, kind="lettre", body="v1", status="approuve")

    with pytest.raises(IntegrityError), transaction.atomic():
        Draft.objects.create(offer=offer, kind="lettre", body="v2", status="approuve")


def test_plusieurs_brouillons_non_approuves_sont_acceptes():
    offer = make_offer()
    Draft.objects.create(offer=offer, kind="lettre", body="v1", status="approuve")
    Draft.objects.create(offer=offer, kind="lettre", body="v2")  # brouillon
    Draft.objects.create(offer=offer, kind="mail", body="m1", status="approuve")  # autre type

    assert offer.drafts.count() == 3


# --- Profile ---


def test_profile_une_seule_ligne():
    Profile.load()

    # id=2 explicite : sinon on testerait la clé primaire en double, pas le CHECK (id = 1).
    with pytest.raises(IntegrityError, match="profile_ligne_unique"), transaction.atomic():
        Profile.objects.create(id=2, full_name="Deuxième profil")


def test_profile_load_renvoie_toujours_le_meme_profil():
    assert Profile.load().pk == Profile.load().pk == 1
