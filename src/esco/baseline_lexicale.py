"""TER — Baseline lexicale France Travail → ESCO (V1 et V2).
Responsable de l'implémentation : Ahamada Rachid RAYID.
Extraction des cellules des notebooks du 2 décembre ; règles conservées.
"""
import argparse, csv, json, re, time, unicodedata
from pathlib import Path
import pandas as pd


def normaliser(texte):
    texte = unicodedata.normalize('NFKD', str(texte or ''))
    texte = ''.join(c for c in texte if not unicodedata.combining(c))
    return re.sub(r'\s+', ' ', texte.casefold()).strip()


def charger_esco(chemin):
    expressions = []
    with open(chemin, encoding='utf-8-sig', newline='') as fichier:
        for ligne in csv.DictReader(fichier):
            uri = (ligne['skillUri'] or '').strip()
            principal = (ligne['competence'] or '').strip()
            if not uri or not principal:
                continue
            libelles = [(principal, 'preferredLabel')]
            libelles.extend((str(x), 'alternativeLabel') for x in json.loads(ligne['altLabels'] or '[]') if str(x).strip())
            for libelle, type_libelle in libelles:
                norme = normaliser(libelle)
                if len(norme) >= 3:
                    expressions.append((norme, libelle, type_libelle, uri, principal))
    return expressions

indices_contextuels = {
    "R": [
        "langage",
        "programmation",
        "python",
        "sql",
        "statistique",
        "rstudio",
        "analyse de données",
        "tidyverse",
        "ggplot2"
    ],

    "CI": [
        "circuits intégrés",
        "circuit intégré",
        "électronique",
        "microélectronique",
        "semi-conducteur"
    ],

    "IC": [
        "circuits intégrés",
        "circuit intégré",
        "électronique",
        "microélectronique",
        "semi-conducteur"
    ]
}



def detecter_libelle_court_contextuel(
    texte, libelle, marge=70
):

    motif = (
        r"(?<![\w&/])"
        + re.escape(libelle)
        + r"(?![\w&/])"
    )

    for match in re.finditer(motif, texte):

        if libelle not in indices_contextuels:
            return True

        debut = max(0, match.start() - marge)

        fin = min(
            len(texte),
            match.end() + marge
        )

        contexte = normaliser(
            texte[debut:fin]
        )

        for indice in indices_contextuels[libelle]:

            motif_indice = (
                r"(?<!\w)"
                + re.escape(normaliser(indice))
                + r"(?!\w)"
            )

            if re.search(motif_indice, contexte):
                return True

    return False

def analyser_libelle_court(texte, libelle):

    motif = (
        r"(?<!\w)"
        + re.escape(libelle)
        + r"(?!\w)"
    )

    detection = bool(re.search(motif, texte))

    if not detection:
        return "non_detecte"

    if detecter_libelle_court_contextuel(
        texte, libelle
    ):
        return "soutenu_par_regles"

    return "a_valider"

def detecter_standard_v2(texte, motifs):

    texte_normalise = normaliser(texte)

    resultats = []
    correspondances_vues = set()

    for element in motifs:

        if element["motif"].search(texte_normalise):

            cle = (
                element["skillUri"],
                element["expression_normalisee"]
            )

            if cle not in correspondances_vues:

                resultats.append({
                    "skillUri": element["skillUri"],
                    "competence_esco": element["competence_esco"],
                    "expression_detectee": element["expression_normalisee"],
                    "libelle_original": element["libelle_original"],
                    "type_libelle": element["type_libelle"],
                    "origine": element["origine"],
                    "statut_detection": "candidat_lexical"
                })

                correspondances_vues.add(cle)

    return resultats

def detecter_court_v2(texte, dictionnaire):

    resultats = []

    for ligne in dictionnaire.itertuples(index=False):

        statut = analyser_libelle_court(
            texte,
            ligne.libelle_original
        )

        if statut != "non_detecte":

            resultats.append({
                "skillUri": ligne.skillUri,
                "competence_esco": ligne.competence_esco,
                "expression_detectee": ligne.libelle_original,
                "libelle_original": ligne.libelle_original,
                "type_libelle": ligne.type_libelle,
                "origine": ligne.origine,
                "statut_detection": statut
            })

    return resultats

def detecter_v2(texte):

    resultats_standards = detecter_standard_v2(
        texte,
        motifs_v2
    )

    resultats_courts = detecter_court_v2(
        texte,
        dictionnaire_court_v2
    )

    return resultats_standards + resultats_courts

def appliquer_baseline_v2(offres):

    resultats = []

    for offre in offres.itertuples(index=False):

        for champ in ["titre", "description"]:

            texte = getattr(offre, champ)

            correspondances = detecter_v2(texte)

            for correspondance in correspondances:

                resultats.append({
                    "job_id": offre.job_id,
                    "titre": offre.titre,
                    "champ_source": champ,
                    **correspondance
                })

    return pd.DataFrame(resultats)

def appliquer_baseline_v1(offres):

    resultats = []

    for offre in offres.itertuples(index=False):

        for champ in ["titre", "description"]:

            texte = getattr(offre, champ)

            correspondances = detecter_standard_v2(
                texte,
                motifs_v1
            )

            for correspondance in correspondances:

                resultats.append({
                    "job_id": offre.job_id,
                    "titre": offre.titre,
                    "champ_source": champ,
                    **correspondance
                })

    return pd.DataFrame(resultats)

import unicodedata

def normaliser_avec_positions(texte):

    texte = str(texte or "")

    caracteres = []
    positions = []

    for i, caractere in enumerate(texte):

        caractere_normalise = unicodedata.normalize(
            "NFKD", caractere
        )

        caractere_normalise = "".join(
            c for c in caractere_normalise
            if not unicodedata.combining(c)
        )

        caractere_normalise = caractere_normalise.casefold()

        for c in caractere_normalise:
            caracteres.append(c)
            positions.append(i)

    texte_intermediaire = "".join(caracteres)

    caracteres_finaux = []
    positions_finales = []

    for match in re.finditer(r"\s+|\S", texte_intermediaire):

        if match.group().isspace():

            caracteres_finaux.append(" ")
            positions_finales.append(
                positions[match.start()]
            )

        else:

            caracteres_finaux.append(match.group())
            positions_finales.append(
                positions[match.start()]
            )

    while caracteres_finaux and caracteres_finaux[0] == " ":
        caracteres_finaux.pop(0)
        positions_finales.pop(0)

    while caracteres_finaux and caracteres_finaux[-1] == " ":
        caracteres_finaux.pop()
        positions_finales.pop()

    return "".join(caracteres_finaux), positions_finales

def extraire_preuves(
    texte,
    expression,
    libelle_court=False,
    marge=100
):

    preuves = []

    if libelle_court:

        texte_recherche = texte
        positions = list(range(len(texte)))

    else:

        texte_recherche, positions = (
            normaliser_avec_positions(texte)
        )

        if texte_recherche != normaliser(texte):
            raise ValueError(
                "Incohérence entre les normalisations"
            )

        expression = normaliser(expression)

    motif = (
        r"(?<!\w)" +
        re.escape(expression) +
        r"(?!\w)"
    )

    for match in re.finditer(motif, texte_recherche):

        debut = positions[match.start()]
        fin = positions[match.end() - 1] + 1

        while (
            fin < len(texte)
            and unicodedata.category(texte[fin]) == "Mn"
        ):
            fin += 1

        preuves.append({
            "preuve_textuelle": texte[debut:fin],
            "position_debut": debut,
            "position_fin": fin,
            "contexte": texte[
                max(0, debut - marge):
                min(len(texte), fin + marge)
            ]
        })

    return preuves

def enrichir_alignements_preuves(
    alignements,
    offres
):

    textes_offres = offres.set_index("job_id")

    resultats = []

    for ligne in alignements.to_dict("records"):

        texte = textes_offres.at[
            ligne["job_id"],
            ligne["champ_source"]
        ]

        expression = ligne["expression_detectee"]

        libelle_court = (
            len(normaliser(expression)) < 3
        )

        preuves = extraire_preuves(
            texte,
            expression,
            libelle_court=libelle_court
        )

        if not preuves:

            raise ValueError(
                f"Preuve absente : "
                f"{ligne['job_id']} - {expression}"
            )

        for preuve in preuves:

            resultats.append({
                **ligne,
                **preuve,
                "nb_occurrences": len(preuves)
            })

    return pd.DataFrame(resultats)

cles = ["job_id", "champ_source", "skillUri", "expression_detectee"]
colonnes_export = ["job_id", "titre", "competence_detectee", "skillUri", "preferredLabel", "evidence", "methode", "champ_source", "expression_detectee", "libelle_original", "type_libelle", "origine", "statut_detection", "position_debut", "position_fin", "nb_occurrences"]
def executer(offres, fonction):
    debut = time.perf_counter()
    resultat = fonction(offres)
    return resultat, time.perf_counter() - debut

def exporter(alignements, offres, version, n, dossier):
    assert not alignements.duplicated(cles).any()
    assert set(alignements.job_id) <= set(offres.job_id)
    preuves = enrichir_alignements_preuves(alignements, offres)
    textes = offres.set_index("job_id")
    for r in preuves.itertuples(index=False):
        assert textes.at[r.job_id, r.champ_source][r.position_debut:r.position_fin] == r.preuve_textuelle
        assert normaliser(r.preuve_textuelle) == normaliser(r.expression_detectee)
    assert set(preuves[cles].itertuples(index=False, name=None)) == set(alignements[cles].itertuples(index=False, name=None))
    detail = preuves.rename(columns={"preuve_textuelle":"competence_detectee", "competence_esco":"preferredLabel", "contexte":"evidence"}).assign(methode=f"baseline_lexicale_{version}")[colonnes_export]
    synthese = detail.sort_values("position_debut").drop_duplicates(cles)
    base = dossier / f"alignements_lexicaux_{version}_{n}"
    synthese.to_csv(str(base)+".csv", index=False, encoding="utf-8-sig")
    detail.to_csv(str(base)+"_preuves.csv", index=False, encoding="utf-8-sig")
    return detail

def bilan(offres, alignements, preuves, version, temps):
    couples = alignements[["job_id", "skillUri"]].drop_duplicates()
    return {"Version":version, "Offres":len(offres), "Couvertes":alignements.job_id.nunique(), "Couverture (%)":round(100*alignements.job_id.nunique()/len(offres),2), "Correspondances":len(alignements), "Occurrences":len(preuves), "Couples":len(couples), "Concepts":couples.skillUri.nunique(), "Temps détection (s)":round(temps,2) if temps is not None else None}



def preparer(chemin_esco, chemin_alias):
    global motifs_v1, motifs_v2, dictionnaire_court_v2
    esco = pd.read_csv(chemin_esco, dtype=str, encoding="utf-8-sig", keep_default_na=False)
    esco["altLabels"] = esco["altLabels"].map(json.loads)
    expressions = charger_esco(chemin_esco)
    dictionnaire_complementaire = pd.read_csv(chemin_alias, dtype=str, encoding="utf-8-sig", keep_default_na=False)
    assert set(dictionnaire_complementaire.skillUri) <= set(esco.skillUri)
    lignes_courtes = []

    for ligne in esco.itertuples(index=False):

        libelles = [
            (ligne.competence, "preferredLabel")
        ]

        libelles += [
            (alt, "alternativeLabel")
            for alt in ligne.altLabels
        ]

        for libelle, type_libelle in libelles:

            expression = normaliser(libelle)

            if 0 < len(expression) < 3:

                lignes_courtes.append({
                    "expression_normalisee": expression,
                    "libelle_original": libelle,
                    "type_libelle": type_libelle,
                    "skillUri": ligne.skillUri,
                    "competence_esco": ligne.competence
                })

    dictionnaire_court = pd.DataFrame(
        lignes_courtes
    ).drop_duplicates().reset_index(drop=True)


    dictionnaire_v2 = pd.DataFrame(
        expressions,
        columns=[
            "expression_normalisee",
            "libelle_original",
            "type_libelle",
            "skillUri",
            "competence_esco"
        ]
    )

    dictionnaire_v2["origine"] = "ESCO"


    masque_exclusion = (
        (dictionnaire_v2["expression_normalisee"] == "avec") &
        (
            dictionnaire_v2["skillUri"] ==
            "http://data.europa.eu/esco/skill/cf532795-a1fd-43bd-8407-6e43f877e6e3"
        )
    )


    dictionnaire_v2 = dictionnaire_v2.loc[~masque_exclusion].copy()

    alias_v2 = dictionnaire_complementaire[[
        "expression_normalisee",
        "alias",
        "skillUri",
        "competence_esco",
        "origine"
    ]].copy()

    alias_v2 = alias_v2.rename(
        columns={"alias": "libelle_original"}
    )

    alias_v2["type_libelle"] = "alias_complementaire"

    dictionnaire_v2 = pd.concat(
        [dictionnaire_v2, alias_v2],
        ignore_index=True
    )


    libelles_courts_v2 = dictionnaire_court.copy()

    libelles_courts_v2["origine"] = "ESCO"

    dictionnaire_v2 = pd.concat(
        [dictionnaire_v2, libelles_courts_v2],
        ignore_index=True
    )

    dictionnaire_v2["libelle_court"] = (
        dictionnaire_v2["expression_normalisee"]
        .str.len().lt(3)
    )


    dictionnaire_standard_v2 = dictionnaire_v2.loc[
        ~dictionnaire_v2["libelle_court"]
    ].copy()

    dictionnaire_court_v2 = dictionnaire_v2.loc[
        dictionnaire_v2["libelle_court"]
    ].copy()


    debut_compilation_v2 = time.perf_counter()

    motifs_v2 = []

    for ligne in dictionnaire_standard_v2.itertuples(index=False):

        motif = re.compile(
            r"(?<!\w)" +
            re.escape(ligne.expression_normalisee) +
            r"(?!\w)"
        )

        motifs_v2.append({
            "motif": motif,
            "expression_normalisee": ligne.expression_normalisee,
            "libelle_original": ligne.libelle_original,
            "type_libelle": ligne.type_libelle,
            "skillUri": ligne.skillUri,
            "competence_esco": ligne.competence_esco,
            "origine": ligne.origine
        })

    temps_compilation_v2 = (
        time.perf_counter() - debut_compilation_v2
    )


    dictionnaire_v1 = pd.DataFrame(
        expressions,
        columns=[
            "expression_normalisee",
            "libelle_original",
            "type_libelle",
            "skillUri",
            "competence_esco"
        ]
    )

    dictionnaire_v1["origine"] = "ESCO"


    debut_compilation_v1 = time.perf_counter()

    motifs_v1 = []

    for ligne in dictionnaire_v1.itertuples(index=False):

        motifs_v1.append({
            "motif": re.compile(
                r"(?<!\w)"
                + re.escape(ligne.expression_normalisee)
                + r"(?!\w)"
            ),
            "expression_normalisee": ligne.expression_normalisee,
            "libelle_original": ligne.libelle_original,
            "type_libelle": ligne.type_libelle,
            "skillUri": ligne.skillUri,
            "competence_esco": ligne.competence_esco,
            "origine": ligne.origine
        })

    temps_compilation_v1 = (
        time.perf_counter() - debut_compilation_v1
    )



def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--esco', default='data/processed/esco_dictionnaire_competences_fr.csv')
    p.add_argument('--alias', default='data/processed/esco_alias_complementaires_fr.csv')
    p.add_argument('--offres', required=True)
    p.add_argument('--version', choices=['v1','v2'], default='v2')
    p.add_argument('--dossier-sortie', required=True)
    a = p.parse_args()
    dossier = Path(a.dossier_sortie)
    dossier.mkdir(parents=True, exist_ok=True)
    offres = pd.read_csv(a.offres, dtype=str, encoding='utf-8-sig', keep_default_na=False)
    assert offres.job_id.is_unique
    assert offres[['job_id','titre','description']].apply(lambda c: c.str.strip().ne('')).all().all()
    preparer(a.esco, a.alias)
    res, temps = executer(offres, appliquer_baseline_v2 if a.version == 'v2' else appliquer_baseline_v1)
    if res.empty:
        res = pd.DataFrame(columns=['job_id','titre','champ_source','skillUri','competence_esco','expression_detectee','libelle_original','type_libelle','origine','statut_detection'])
        raise ValueError('Aucune correspondance : aucun export effectué.')
    preuves = exporter(res, offres, a.version, len(offres), dossier)
    print(bilan(offres, res, preuves, a.version, temps))

if __name__ == '__main__':
    main()
