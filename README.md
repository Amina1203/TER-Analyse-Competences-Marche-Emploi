# TER — Analyse des compétences du marché de l'emploi

Constituer un corpus d'offres Data/IA France Travail et comparer l'extraction et le rapprochement des compétences vers le référentiel européen ESCO.

## État de cette branche

`codex/integration-finale-ter` réunit **Amina** (`amina-france-travail`) et **Ania** (`feature/generatif`, incluant son nettoyage et les annotations de Reda). Elle n'est pas fusionnée dans `master`.

**La contribution finale de Rayid reste en attente** : code de la baseline lexicale V2, dictionnaire ESCO, sorties lexicales sur les 100 offres et annotations Rayid. Aucune ancienne version de sa branche n'est utilisée pour les remplacer. Les scores publiés par Ania sont conservés comme références, mais l'évaluation collective ne peut pas encore être relancée depuis cette seule branche.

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
| ESCO et baseline lexicale V2 | Rayid — intégration finale attendue | Code, notice et données à intégrer après son push final |
| LLM, embeddings, rapprochement et évaluation commune | Ania Aït Cherif | [Méthode sémantique et évaluation](src/generatif/README.md) |
| Annotation | Amina, Ania, Rayid et Reda | Sources ci-dessous ; Rayid non encore intégrée |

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
    resultats_gold*.csv    références de scores publiées par Ania
    erreurs_gold*.csv      références d'erreurs associées
notebooks/                 analyse finale des 552 offres
src/
  france_travail/          collecte, contrôles, nettoyage, textes, échantillonnage
  generatif/               LLM, embeddings, modèle de gold, évaluation
  esco/                    contribution finale de Rayid en attente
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

Le manifeste contient les imports externes réellement utilisés : `requests`, `python-dotenv`, `pandas`, `numpy`, `openpyxl`, `matplotlib`, plus `notebook` et `ipykernel` pour ouvrir les notebooks. Aucune version n'est figée artificiellement ; un verrouillage pourra suivre la validation de l'environnement commun et du code final de Rayid.

Prérequis externes :

- **Nouvelle collecte** : accès API Offres d'emploi v2, `CLIENT_ID` et `CLIENT_SECRET` dans l'environnement ou un `.env` local non suivi. Inutile de relancer l'API pour consulter les données historiques livrées.
- **Recalcul du nettoyage géographique** : fichiers INSEE 2026 à installer suivant la [notice de nettoyage](src/france_travail/README.md).
- **Méthode sémantique** : Ollama local, modèles `qwen2.5:7b` et `bge-m3`, dictionnaire ESCO français. Voir la [notice d'Ania](src/generatif/README.md).
- **ESCO / baseline** : fichiers, code et consignes définitifs attendus de Rayid.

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

### 3. Méthodes et annotations — après intégration finale de Rayid

La baseline doit utiliser le code et les paramètres définitifs de Rayid, sans les reconstituer à partir des seuls CSV historiques. La méthode sémantique est décrite dans la notice d'Ania.

Les sorties sémantiques publiées sont deux lots complémentaires : sans suffixe pour les 25 premières offres ; `_75` pour les 75 autres. **Les deux lots sont nécessaires aux scores enregistrés.** Une relance en un seul lot de 100 doit être isolée de ces sorties pour éviter leur cumul ; ne pas supprimer automatiquement les fichiers scientifiques livrés.

`preparer_gold_standard.py` crée le **modèle vide** d'annotation : ce n'est pas une étape à relancer pour évaluer les classeurs remplis. Il peut réécrire le modèle existant.

### 4. Évaluer les 100 offres — actuellement en attente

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
| Classeur final de Rayid dans `data/annotation/gold_annotes/` | 25 attendues | À confirmer lors de son intégration | Absent pour le moment |

Le chargeur lit les classeurs remplis de `gold_annotes/` **et** le chemin explicite du classeur final d'Amina. Il ne modifie aucun classeur et ne crée pas de copie. Les anciens fichiers locaux d'Amina ne sont pas recherchés. `gold_standard.xlsx`, modèle vide, n'est pas chargé.

**Couverture actuelle : 75 offres et 1 468 compétences annotées.** Ce n'est pas le gold collectif complet. Les propositions initiales de la partie Amina ont pu être préparées avec assistance IA, puis ont été relues, vérifiées et validées manuellement par Amina Boudaouine. La validation humaine conserve les rapprochements faibles comme discutables.

## Résultats principaux déjà publiés par Ania

Ces valeurs sont conservées dans `data/annotation/resultats_gold.csv`. Elles correspondent à l'évaluation collective publiée de **100 offres et 1 985 compétences**, pas à un recalcul sur les 75 offres annotées actuellement intégrées. Les entrées finales de Rayid restent nécessaires pour les reproduire depuis cette branche.

| Méthode | F1 extraction | F1 alignement | F1 alignement sans faible |
| --- | ---: | ---: | ---: |
| Baseline lexicale | 0,330 | 0,274 | 0,285 |
| Embeddings seuls | 0,597 | 0,261 | 0,270 |
| Embeddings + LLM | 0,597 | 0,332 | 0,337 |
| Hybride | 0,624 | 0,345 | 0,348 |

Le tableau complet et l'interprétation sont dans la notice d'Ania. `erreurs_gold.csv` et `erreurs_gold_sans_faible.csv` permettent l'analyse qualitative. Les quatre offres sans détection lexicale sont conservées dans l'évaluation collective, conformément au protocole documenté.

## Limites et état avant remise

Le corpus dépend du stock actif, des mots-clés et de codes ROME parfois incohérents. Les champs structurés sont incomplets. Le gold repose sur un annotateur par offre ; trois offres du jeu de réglage des seuils figurent également dans l'évaluation, comme indiqué dans la notice d'Ania.

Retirer contact/agence du JSON public n'anonymise pas les textes libres et n'efface pas l'ancien brut de l'historique Git. La décision collective sur la confidentialité de cet historique reste à traiter avant diffusion finale. Aucun `.env`, secret ou fichier local d'outillage ne doit être ajouté au dépôt.

Avant remise : intégrer la version finale de Rayid, confirmer ses auteurs et dépendances, vérifier le gold complet et réexécuter les évaluations, puis faire relire cette branche avant toute fusion dans `master`.
