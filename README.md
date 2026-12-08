# TER — Analyse des compétences du marché de l'emploi

Constituer un corpus d'offres Data/IA France Travail et comparer l'extraction et le rapprochement des compétences vers le référentiel européen ESCO.

## État de cette branche

`codex/integration-finale-ter` réunit **Amina** (`amina-france-travail`), **Ania** (`feature/generatif`, incluant son nettoyage et les annotations de Reda) et **Rayid** (`feature/esco`, version finale `254adbf`). Elle n'est pas fusionnée dans `master`.

Les trois contributions finales sont présentes : code lexical V2, dictionnaire, alias, résultats des méthodes et annotations des quatre membres. Les entrées collectives restent uniques : les scripts utilisent l'échantillon partagé des 100 offres et les golds finaux sans copie manuelle. Voir [l'audit d'intégration](#validation-finale) pour les vérifications, les résultats et la portée de l'assainissement de l'historique final.

## Objectif, périmètre et pipeline

Les recherches portent sur Data Analyst, Data Scientist, Data Engineer, Machine Learning Engineer et Développeur IA, pour des CDI, CDD et alternances. La fenêtre de recherche porte sur un an ; l'API renvoie le stock accessible au moment de la collecte, pas l'historique exhaustif des offres publiées pendant cette année.

```text
France Travail : 664 occurrences
  -> déduplication par identifiant : 615 offres uniques (Amina)
  -> nettoyage métier et exclusions tracées : 552 offres finales (Ania)
  -> préparation légère des textes, description originale conservée (Amina)
  -> échantillon commun : 25 offres historiques + 75 = 100 offres (Amina)
  -> extraction lexicale / LLM puis rapprochement vers ESCO (Rayid / Ania)
  -> comparaison au Gold Standard annoté par les quatre membres
  -> évaluation extraction, retrieval ESCO et alignement final (Ania)
```

Le gold est une référence annotée manuellement, distincte des prédictions des méthodes. L'hybride évalué est l'union des concepts retenus par la baseline lexicale et par la chaîne embeddings + LLM.

## Contributions

| Partie | Responsable | Documentation |
| --- | --- | --- |
| Collecte, contrôles, textes, EDA, échantillonnage | Amina Boudaouine | [Chaîne France Travail](src/france_travail/README_collecte_amina.md), [contribution détaillée](reports/amina_partie_france_travail.md) |
| Nettoyage, exclusions et modèle de données | Ania Aït Cherif | [Nettoyage](src/france_travail/README.md), [MCD/MOD](data/processed/mcd_mod.md), [dictionnaire](data/processed/dictionnaire_donnees.md) |
| ESCO et baseline lexicale V2 | Ahamada Rachid RAYID | [Exploration, baseline et notebooks](src/esco/README.md) |
| LLM, embeddings, rapprochement et évaluation commune | Ania Aït Cherif | [Méthode sémantique et évaluation](src/generatif/README.md) |
| Annotation | Amina, Ania, Rayid et Reda | 25 offres par membre ; sources finales ci-dessous |

Les scripts intégrés indiquent leur auteur. Les adaptations du chargeur d'évaluation pour la contribution d'Amina sont identifiées séparément et ne changent pas les métriques d'Ania.

## Deux notebooks France Travail à conserver

| Notebook | Étape | Effectif et usage |
| --- | --- | --- |
| [Collecte initiale](src/france_travail/collecte_france_travail.ipynb) | Avant nettoyage métier | **615 offres uniques**, issues de **664 occurrences** ; analyse de la collecte historique et de sa complétude |
| [Analyse finale](notebooks/analyse_france_travail_final.ipynb) | Après nettoyage d'Ania | **552 offres** ; contrats, ROME, mois, géographie, valeurs manquantes, descriptions et drapeaux suspects |

**Les deux sont utilisés dans le rapport.** Ils répondent à deux questions différentes et ne sont pas des versions concurrentes. Le [notebook de nettoyage d'Ania](src/france_travail/preparation_offres.ipynb) explique les transformations entre ces étapes.

## Organisation

```text
data/
  raw/                     JSON public des 615 offres ; jeu fictif de test
  processed/               corpus 552, textes, échantillons, sorties des méthodes
  annotation/
    gold_standard.xlsx     modèle vide, pas le gold rempli
    gold_standard_amina_regles_harmonisees.xlsx  source finale d'Amina
    gold_annotes/
      gold_Ania.xlsx       annotations finales d'Ania ET Reda (50 offres)
      gold_standard_Rayid.xlsx  annotations finales de Rayid (25 offres)
    resultats_gold*.csv    références de scores publiées par Ania
    erreurs_gold*.csv      références d'erreurs associées
notebooks/                 analyse finale des 552 offres
src/
  france_travail/          collecte, contrôles, nettoyage, textes, échantillonnage
  generatif/               LLM, embeddings, modèle de gold, évaluation
  esco/                    dictionnaire, baseline V1/V2 et trois notebooks ESCO
reports/                   contributions et comptes rendus datés
slides/                    emplacement prévu pour les présentations
requirements.txt          dépendances Python de la chaîne intégrée
```

Les anciens comptes rendus décrivent des états datés, pas l'état actuel d'intégration. Les éventuels fichiers locaux non suivis ne font pas partie des livrables Git.

## Dépendances et installation

Python **3.10 ou plus récent** est recommandé. Depuis la racine du dépôt :

```bash
python -m venv .venv
# Activer cet environnement selon le système, puis :
python -m pip install -r requirements.txt
```

Le manifeste contient les imports externes réellement utilisés : `requests`, `python-dotenv`, `pandas`, `numpy`, `openpyxl`, `matplotlib`, plus `notebook` et `ipykernel` pour ouvrir les notebooks. Les versions de l'environnement de validation sont indiquées dans la section Validation finale ; le manifeste commun ne contient pas de dépendance supplémentaire non utilisée.

Prérequis externes :

- **Nouvelle collecte** : accès API Offres d'emploi v2, `CLIENT_ID` et `CLIENT_SECRET` dans l'environnement ou un `.env` local non suivi. Inutile de relancer l'API pour consulter les données historiques livrées.
- **Reproduction complète du nettoyage 615 → 552** : télécharger les trois tables du COG INSEE 2026 `v_commune_2026.csv`, `v_departement_2026.csv` et `v_region_2026.csv`, puis les placer dans `data/raw/insee/`, suivant la [notice et le lien de téléchargement](src/france_travail/README.md#récupérer-les-tables-insee). Ces fichiers externes ne sont pas versionnés. Le nettoyage lit le JSON public nettoyé, jamais l'ancien JSON brut. Les analyses et évaluations à partir des 552 offres déjà livrées ne nécessitent pas ces tables.
- **Méthode sémantique** : Ollama local, modèles `qwen2.5:7b` et `bge-m3`, dictionnaire ESCO français. Voir la [notice d'Ania](src/generatif/README.md).
- **ESCO / baseline** : le dictionnaire français, les alias et le code final sont livrés ; la baseline s'exécute avec ces fichiers et l'échantillon commun. Les CSV bruts officiels ESCO ne sont nécessaires que pour reconstruire le dictionnaire et réexécuter l'exploration complète ; voir [la notice de Rayid](src/esco/README.md).

## Ordre d'exécution

Toutes les commandes suivantes sont lancées à la racine. Les scripts principaux résolvent leurs fichiers depuis le dépôt via leur emplacement ; suivre les indications de la première cellule des notebooks.

### 1. Consulter et vérifier les données livrées

```bash
python src/france_travail/verifier_collecte.py
python src/france_travail/verifier_offres_propres.py
python -m notebook
```

Ouvrir les deux notebooks identifiés ci-dessus pour consulter les analyses initiale et finale, sans nouvelle collecte.

### 2. Reconstruire les données, seulement si nécessaire

1. `collect_offres.py` : OAuth2, pagination, JSON brut horodaté et déduplication. Une nouvelle collecte observe un stock différent ; elle ne reconstitue pas le corpus historique.
2. `nettoyer_json_public.py` : retire récursivement contact/agence. Ses noms d'entrée et de sortie visent la collecte historique ; l'entrée brute n'est pas livrée dans l'arbre courant. Ne pas écraser le JSON public de référence avec une autre collecte.
3. `verifier_collecte.py` : contrôle le JSON public.
4. `nettoyage.py` : nettoyage approfondi d'Ania avec INSEE et exclusions manuelles ; régénère le CSV nettoyé et les retraits. Cette étape réécrit ses sorties : elle n'est pas nécessaire pour lire les 552 offres déjà présentes.
5. Préparation et échantillonnage :

```bash
python src/france_travail/preparer_offres_extraction.py
python src/france_travail/preparer_echantillon_100.py
```

La description originale et les 25 offres historiques sont conservées. Les textes normalisés ne changent que la casse et les espaces ; la ponctuation technique reste présente. L'échantillonnage utilise la graine 42 et prévient les répétitions exactes de texte. Sur le fichier existant, le mode correction est limité aux six identifiants déjà autorisés.

### 3. Méthodes et annotations

La baseline utilise `src/esco/baseline_lexicale.py`, version V2, le dictionnaire et les alias livrés. Exemple de validation dans un dossier distinct des résultats historiques :

```bash
python -X utf8 src/esco/baseline_lexicale.py --esco data/processed/esco_dictionnaire_competences_fr.csv --alias data/processed/esco_alias_complementaires_fr.csv --offres data/processed/echantillon_100_offres.csv --version v2 --dossier-sortie reports/validation_v2
```

Les sorties de référence restent dans `data/processed/`. Conserver les trois notebooks de Rayid : `exploration_esco.ipynb`, `baseline_lexicale_reunion_02_decembre_detaillee.ipynb` et `baseline_lexicale_reunion_02_decembre_evaluation.ipynb`. La méthode sémantique est décrite dans la notice d'Ania.

Les sorties sémantiques publiées sont deux lots complémentaires : sans suffixe pour les 25 premières offres ; `_75` pour les 75 autres. **Les deux lots sont nécessaires aux scores enregistrés.** Une relance en un seul lot de 100 doit être isolée de ces sorties pour éviter leur cumul ; ne pas supprimer automatiquement les fichiers scientifiques livrés.

`preparer_gold_standard.py` crée le **modèle vide** d'annotation : ce n'est pas une étape à relancer pour évaluer les classeurs remplis. Il peut réécrire le modèle existant.

### 4. Évaluer les 100 offres

```bash
python -X utf8 src/generatif/evaluation_gold.py --verifier-entrees
python -X utf8 src/generatif/evaluation_gold.py
python -X utf8 src/generatif/evaluation_gold.py --sans-faible
```

Le premier appel vérifie les entrées et la couverture du gold sans écrire de résultat. Les deux autres réécrivent les scores et erreurs seulement après les contrôles d'entrée. L'évaluation finale refuse un échantillon différent de 100 identifiants uniques ou un gold qui ne couvre pas exactement ces identifiants.

## Gold Standards : sources et lecture automatique

| Source | Offres | Lignes annotées | Statut |
| --- | ---: | ---: | --- |
| `data/annotation/gold_standard_amina_regles_harmonisees.xlsx` | 25 | 562 | Final, relu et validé humainement par Amina ; lu à son emplacement original |
| `data/annotation/gold_annotes/gold_Ania.xlsx` | 50 | 906 | Final, annotations d'Ania (501) et de Reda (405) |
| `data/annotation/gold_annotes/gold_standard_Rayid.xlsx` | 25 | 517 | Final, intégré depuis `254adbf` |

Le chargeur lit les classeurs remplis de `gold_annotes/` **et** le chemin explicite du classeur final d'Amina. Il ne modifie aucun classeur et ne crée pas de copie. Les anciens fichiers locaux d'Amina ne sont pas recherchés. `gold_standard.xlsx`, modèle vide, n'est pas chargé.

**Couverture finale : 100 offres et 1 985 compétences annotées**, réparties entre quatre annotateurs dans trois classeurs remplis (Ania et Reda partagent le même classeur). Les 1 423 correspondances ESCO comprennent 497 fortes, 807 moyennes et 119 faibles. Les 562 compétences sans concept distinguent 335 absences dans ESCO et 227 cas sans concept assez pertinent. Les propositions initiales de la partie Amina ont pu être préparées avec assistance IA, puis ont été relues, vérifiées et validées manuellement par Amina Boudaouine. La validation humaine conserve les rapprochements faibles comme discutables.

## Résultats principaux déjà publiés par Ania

Ces valeurs sont conservées dans `data/annotation/resultats_gold.csv` et sa variante `_sans_faible`. Elles correspondent à l'évaluation collective de **100 offres et 1 985 compétences**. Le contrôle final de leur reproduction est décrit dans [l'audit d'intégration](#validation-finale).

| Méthode | F1 extraction | F1 alignement | F1 alignement sans faible |
| --- | ---: | ---: | ---: |
| Baseline lexicale | 0,330 | 0,274 | 0,285 |
| Embeddings seuls | 0,597 | 0,261 | 0,270 |
| Embeddings + LLM | 0,597 | 0,332 | 0,337 |
| Hybride | 0,624 | 0,345 | 0,348 |

Le tableau complet et l'interprétation sont dans la notice d'Ania. `erreurs_gold.csv` et `erreurs_gold_sans_faible.csv` permettent l'analyse qualitative. Les quatre offres sans détection lexicale sont conservées dans l'évaluation collective, conformément au protocole documenté.

## Limites et état avant remise

Le corpus dépend du stock actif, des mots-clés et de codes ROME parfois incohérents. Les champs structurés sont incomplets. Le gold repose sur un annotateur par offre ; trois offres du jeu de réglage des seuils figurent également dans l'évaluation, comme indiqué dans la notice d'Ania.

Retirer contact/agence du JSON public n'anonymise pas par principe tous les textes libres. L'ancien JSON brut a en outre été retiré de tous les commits de cette branche finale par une réécriture limitée à celle-ci. Le contrôle des contenus de son historique n'a détecté ni courriel d'annonce ni champ de contact renseigné. Aucun `.env`, secret ou fichier local d'outillage ne doit être ajouté au dépôt.

Les trois contributions et les annotations des quatre membres sont intégrées. L'historique final assaini peut être fusionné dans une branche `master` dont l'histoire est également saine. Ne pas refusionner ensuite les anciennes branches de travail non assainies : cela pourrait réintroduire l'ancienne histoire. Les autres branches et les anciennes copies du dépôt n'ont pas été réécrites ; l'opération ne constitue donc pas une purge globale de GitHub. Aucun merge dans `master` n'a été effectué.


## Validation finale

Validation réalisée le **8 décembre 2026** après intégration du commit final de Rayid `254adbf`. `master` n'a pas été modifiée.

- Installation réussie de `requirements.txt` dans un environnement virtuel neuf ; `pip check` sans conflit.
- Contrôle `--verifier-entrees`, évaluation standard et évaluation `--sans-faible` terminés avec un code de sortie nul, sans copie manuelle de gold.
- Les deux CSV de scores sont **identiques octet pour octet** aux références publiées par Ania. Les valeurs du rapport sont leurs arrondis à deux décimales (arrondi décimal usuel, par exemple 0,425 → 0,43).
- Les fichiers d'erreurs contiennent exactement les mêmes enregistrements, multiplicités comprises : **8 217** avec faible et **8 088** sans faible. Seul leur ordre de génération change avec l'ordre de chargement des trois classeurs ; l'ordre historique versionné a été conservé après comparaison exhaustive, sans changement de contenu scientifique.
- Le script final de la baseline V2 a été relancé dans un dossier temporaire distinct : les deux CSV reproduisent les empreintes SHA-256 annoncées par Rayid, à l'octet près. Temps de détection observé : 486,64 s ; ce temps dépend de la machine et ne constitue pas un écart de résultat.
- Les deux notebooks France Travail et les trois notebooks ESCO sont conservés sans modification. Les 14 scripts Python finaux portent une attribution explicite.

| Contrôle | Résultat observé |
| --- | --- |
| Chaîne de données | 664 occurrences → 615 identifiants uniques → 552 offres finales |
| Échantillon commun | 100 identifiants uniques, sans description ni texte normalisé exactement répété |
| Gold, quatre annotateurs | 100 offres ; 1 985 compétences ; 25 offres par membre |
| Concepts du gold | 1 423 correspondances : 497 fortes, 807 moyennes et 119 faibles |
| Sans concept | 335 absences dans ESCO ; 227 cas sans concept assez pertinent |
| Baseline lexicale V2 | 698 détections ; 666 paires offre–URI ; 134 concepts ; 96 offres couvertes |
| Méthode sémantique | 1 518 compétences extraites ; 989 reliées ; 923 paires offre–URI ; 361 concepts ; 100 offres couvertes |

Environnement de validation : Python 3.12.2, pandas 3.1.2, numpy 2.5.5, requests 2.34.2, openpyxl 3.1.5, matplotlib 3.11.2, python-dotenv 1.2.4, notebook 7.6.6 et ipykernel 7.4.0. Les imports de Rayid sont déjà couverts par le manifeste commun ; aucune dépendance supplémentaire n'a été ajoutée artificiellement.

## Assainissement de l'historique final

L'ancien fichier `data/raw/offres_france_travail_2026-10-31_13-43.json` a été retiré de tous les commits atteignables depuis `codex/integration-finale-ter`, sans réécrire les autres branches. Son ancien blob n'est plus atteignable dans cette histoire. L'arbre du projet était strictement identique avant et après filtrage ; seules ces précisions de documentation ont ensuite été ajoutées.

Les contrôles ont été relancés après réécriture : entrées du gold, évaluations avec et sans confiance faible, contrôles des CSV, préparation des textes, échantillon de 100 et exécution des deux notebooks France Travail. Les six notebooks sont syntaxiquement valides et tous les livrables scientifiques sont conservés sans changement. Les notebooks qui reconstruisent des données externes nécessitent les prérequis INSEE ou ESCO décrits dans leurs notices ; la réécriture Git ne change pas leurs fichiers ni leurs dépendances.

Le scan des contenus historiques atteignables depuis la branche finale n'a détecté ni fichier `.env`, ni forme de courriel, ni champ JSON contact/agence non vide, ni motif usuel de secret. Les noms et adresses d'auteur Git sont conservés pour l'attribution ; ils ne sont pas des champs de contact issus des offres. Un contrôle automatisé ciblé ne constitue pas une garantie absolue de l'absence de toute information sensible possible.

**Portée exacte :** le filtrage porte uniquement sur la branche finale. L'ancienne branche `amina-france-travail`, notamment, conserve son ancien historique ; le fichier reste donc récupérable à partir de ces autres références. Un clone de tout le dépôt peut les récupérer. Ne pas présenter cette opération comme une suppression globale ou définitive de toutes les copies hébergées par GitHub ; une telle purge nécessiterait de traiter séparément les autres références et les copies conservées. Pour vérifier ou transmettre seulement l'histoire assainie, utiliser un téléchargement ou un clone limité à la branche finale (ou à `master` après fusion et vérification).
