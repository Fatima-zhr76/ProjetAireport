from datetime import datetime
from stat1 import afficher_statistiques
from donnees import (
    charger_voyages,
    ajouter_voyage_donnees,
    rechercher_par_destination,
    supprimer_voyage_donnees
)
from api import (
    estimer_prix_vol,
    estimer_prix_hotel,
    verifier_disponibilite,
    calculer_avantage_professionnel,
    PRIX_NUIT_PAR_ETOILE
)

def demander_entier(message, min_val=1, max_val=None):
    while True:
        try:
            valeur = int(input(message))
            if valeur < min_val or (max_val is not None and valeur > max_val):
                print(f"Veuillez entrer un nombre entre {min_val} et {max_val if max_val else 'plus'}.")
                continue
            return valeur
        except ValueError:
            print("Erreur : veuillez entrer un nombre valide.")

def demander_oui_non(message):
    while True:
        rep = input(f"{message} (oui/non) : ").strip().lower()
        if rep in ["oui", "o", "yes"]:
            return True
        elif rep in ["non", "n", "no"]:
            return False
        print("Veuillez répondre par 'oui' ou 'non'.")

def demander_date(message):
    while True:
        date_str = input(f"{message} [YYYY-MM-DD] : ").strip()
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return date_str
        except ValueError:
            print("Format invalide. Utilisez YYYY-MM-DD (ex: 2026-07-15).")

def ajouter_offre_voyage():
    print("\n--- NOUVELLE OFFRE DE VOYAGE ---")
    nom = input("Nom du voyageur : ").strip()
    prenom = input("Prénom du voyageur : ").strip()
    pays_depart = input("Pays de départ : ").strip()
    destination = input("Destination souhaitée : ").strip()
    date_depart = demander_date("Date de départ")
    date_retour = demander_date("Date de retour")
    nb_nuits = demander_entier("Nombre de nuits à l'hôtel : ", min_val=1)
    etoiles = demander_entier("Nombre d'étoiles de l'hôtel (3, 4 ou 5) : ", min_val=3, max_val=5)
    print("\n--- AVANTAGES PROFESSIONNELS ---")
    secteur = input("Quel est votre secteur professionnel ? (ex: Santé, Éducation, IT, Autre) : ").strip()
    a_amicale = demander_oui_non("Votre entreprise/amicale offre-t-elle des conventions de voyage ?")
    if not verifier_disponibilite():
        print("\n[!] Désolé, il n'y a plus de places disponibles pour cette date.")
    else:
        prix_vol = estimer_prix_vol(destination)
        prix_nuit = PRIX_NUIT_PAR_ETOILE.get(etoiles, 200)
        prix_hotel = estimer_prix_hotel(etoiles, nb_nuits)
        prix_brut = prix_vol + prix_hotel
        avantage = calculer_avantage_professionnel(secteur, a_amicale, nb_nuits, prix_nuit)
        reduction_pourcent = (prix_vol * avantage["remise_pourcent"]) / 100
        economie_totale = avantage["reduction_nuits"] + reduction_pourcent
        prix_final = max(0, prix_brut - economie_totale)
        voyage = {
            "nom": nom,
            "prenom": prenom,
            "depart": pays_depart,
            "destination": destination,
            "date_depart": date_depart,
            "date_retour": date_retour,
            "nb_nuits": nb_nuits,
            "etoiles": etoiles,
            "secteur": secteur,
            "a_amicale": a_amicale,
            "prix_brut": round(prix_brut, 2),
            "economie_totale": round(economie_totale, 2),
            "prix_final": round(prix_final, 2),
            "avantage_message": avantage["message"]
        }
        print("\n" + "-" * 45)
        print("           RÉSUMÉ DE LA RÉSERVATION")
        print("-" * 45)
        print(f"Voyageur   : {prenom} {nom} ({secteur})")
        print(f"Trajet     : {pays_depart} -> {destination}")
        print(f"Dates      : du {date_depart} au {date_retour} ({nb_nuits} nuits, {etoiles}*)")
        print(f"Prix brut  : {prix_brut:.2f} TND (Vol: {prix_vol} | Hôtel: {prix_hotel})")
        print(f"Avantage   : {avantage['message']}")
        print(f"Économie   : -{economie_totale:.2f} TND")
        print(f"PRIX FINAL : {prix_final:.2f} TND")
        print("-" * 45)

        if demander_oui_non("Confirmer et enregistrer cette réservation ?"):
            vid = ajouter_voyage_donnees(voyage)
            print(f"Succès ! Réservation enregistrée sous l'ID #{vid}.")
        else:
            print("Réservation annulée.")


def afficher_reservations(liste):
    if not liste:
        print("\nAucune réservation trouvée.")
    else:
        print("\n" + "=" * 60)
        for v in liste:
            ligne_1 = f"[ID #{v['id']}] {v['prenom']} {v['nom']} | {v['depart']} -> {v['destination']}"
            ligne_2 = f"   Dates: {v['date_depart']} au {v['date_retour']} | Hôtel {v['etoiles']}* ({v['nb_nuits']} nuits)"
            ligne_3 = f"   Prix final: {v['prix_final']} TND (Économie: {v['economie_totale']} TND)"
            separateur = "-" * 60
            print(ligne_1 + "\n" + ligne_2 + "\n" + ligne_3 + "\n" + separateur)
def menu_principal():
    while True:
        print("\n" + "=" * 45)
        print("   AGENCE DE VOYAGE & AVANTAGES AMICALE")
        print("=" * 45)
        print("1. Afficher toutes les réservations")
        print("2. Ajouter une offre de voyage")
        print("3. Rechercher par destination")
        print("4. Comparaison des prix")
        print("5. Supprimer une réservation")
        print("6. Quitter")
        print("=" * 45)
        choix = input("Votre choix (1-6) : ").strip()
        if choix == "1":
            afficher_reservations(charger_voyages())
        elif choix == "2":
            ajouter_offre_voyage()
        elif choix == "3":
            dest = input("Entrez la destination à rechercher : ").strip()
            afficher_reservations(rechercher_par_destination(dest))
        elif choix == "4":
            afficher_statistiques()
        elif choix == "5":
            id_sup = demander_entier("ID de la réservation à supprimer : ", min_val=1)
            if supprimer_voyage_donnees(id_sup):
                print(f"Réservation #{id_sup} supprimée avec succès.")
            else:
                print("ID introuvable.")
        elif choix == "6":
            print("Merci d'avoir utilisé notre programme. À bientôt !")
            break
        else:
            print("Choix invalide, veuillez entrer un chiffre entre 1 et 6.")
if __name__ == "__main__":
    menu_principal()