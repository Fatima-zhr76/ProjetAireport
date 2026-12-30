import json
import os
FICHIER_DONNEES = "voyages.json"


def charger_voyages():
    if not os.path.exists(FICHIER_DONNEES):
        return []
    try:
        with open(FICHIER_DONNEES, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def sauvegarder_voyages(voyages):
    with open(FICHIER_DONNEES, "w", encoding="utf-8") as f:
        json.dump(voyages, f, indent=4, ensure_ascii=False)


def ajouter_voyage_donnees(nouveau_voyage):
    voyages = charger_voyages()
    id_max = 0
    for v in voyages:
        if v["id"] > id_max:
            id_max = v["id"]
    nouveau_id = id_max + 1
    nouveau_voyage["id"] = nouveau_id
    voyages.append(nouveau_voyage)
    sauvegarder_voyages(voyages)
    return nouveau_id


def rechercher_par_destination(destination):
    voyages = charger_voyages()
    resultats = []
    cible = destination.strip().lower()
    for v in voyages:
        if cible in v["destination"].lower():
