# bible-data — schéma CSV + SQLite pour textes bibliques interlinéaires et multilingues

Pipeline qui agrège les données publiques (STEPBible TVTMS/TAHOT/TAGNT, SWORD/CrossWire, eBible.org USFM + corpus parallèle, MorphGNT/SBLGNT, USFM Paratext) dans un schéma simple : **canons, livres, textes, références, unités d'analyse (UA), correspondances** (+ lexique Strong's et codes de morphologie), d'abord en CSV, puis chargé dans une base **SQLite** (`db/bible.db`), interrogeable par API JSON read-only.

## Arborescence

```
bible-data/
  schema/            # schema.sql (DDL SQLite) + *.csv (en-têtes + exemples; books.csv = 74 livres)
  scripts/           # fetch_*.py, parse_*.py, build_sqlite.py, make_interlinear.py, serve_api.py, download_sources.sh
  data/              # échantillons téléchargés (STEPBible, corpus eBible, SBLGNT cloné hors de ce dossier)
  derived/           # CSV produits par les parseurs
  db/bible.db        # base SQLite construite
```

## Schéma (8 tables)

| table | rôle | clés/liens |
|---|---|---|
| `canons` | canons (protestant 66, catholique 73, orthodoxe, éthiopien) | PK canon_id |
| `books` | livres : codes USFM + OSIS, noms EN/FR, testament, chapitres | PK book_id, FK canon_id |
| `texts` | versions (titre, langue ISO, script, format, licence, URL source, nom SWORD) | PK text_id |
| `references` | références normalisées (OSIS `Gen.1.1`, marqueur USFM `\c 1 \v 1`, vref) | PK ref_id, FK book_id |
| `units_analysis` | **UA = unités d'analyse** : un token par ligne (surface, lemme, POS, morph, Strong, glose, translittération, phonétique, traduction) | PK ua_id, FK text_id, ref_id |
| `correspondences` | correspondances inter-textes : `parallel_verse`, `versification`, `strong`, `lemma`, `cross_reference`, `proper_name` | FK text_a/ref_a/ua_a, text_b/ref_b/ua_b |
| `lexicon` | entrées Strong's (TBESH/TBESG) | PK strong |
| `morphology_codes` | expansion des codes morpho (TEGMC/TEHMC) | PK (code, language) |

## Utilisation

```sh
cd bible-data
python3 scripts/gen_schema_csvs.py          # régénère schema/*.csv
python3 scripts/parse_stepbible.py          # TAGNT (Jn 1:1-5) + TAHOT (Gn 1:1-3) -> derived/
python3 scripts/parse_morphgnt.py           # SBLGNT Jn 1:1-5
python3 scripts/parse_ebible.py             # corpus eBible fraLSG / engKJV2006 / grcTisch + parallèles
python3 scripts/parse_tvtms.py              # correspondances de versification TVTMS
python3 scripts/parse_lexicon_morph.py      # lexique Strong + codes morpho
python3 scripts/parse_usfm.py data/ebible/tests/.../1JN.usfm --text-id heblb --max-verses 10
python3 scripts/build_sqlite.py             # -> db/bible.db + contrôles
python3 scripts/make_interlinear.py --ref John.1.1 --text TAGNT   # table interlinéaire (1 col/mot, 1 ligne/niveau)
python3 scripts/serve_api.py               # API JSON read-only sur http://127.0.0.1:8765/api/
```

Télécharger toutes les sources sur votre machine : `sh scripts/download_sources.sh ./data-downloads` (voir `SOURCES.md`).

## Exemple de sortie interlinéaire (Jn 1:1, TAGNT)

Ligne 1 = formes grecques ; lignes suivantes = translittération, lemme, Strong, morphologie, glose, traduction — une colonne par mot, prêtes pour Excel/Calc/Writer.

## SQLite sur votre réseau local

SQLite = un seul fichier `bible.db`. Deux options sur VOTRE réseau (rien n'est exposé depuis ce bac à sable) :

1. **Partage de fichier** (plus simple, lecture seule recommandée) : partagez le dossier `db/` en SMB/NFS ; ouvrez `bible.db` en read-only depuis chaque poste (mode WAL activé ; éviter les écritures concurrentes).
2. **Petite API read-only** : sur une machine du LAN, `python3 scripts/serve_api.py --db /chemin/bible.db --host 0.0.0.0 --port 8765`, puis pare-feu + éventuellement un proxy authentifiant (ex. Caddy/nginx avec basic auth) devant. L'API n'accepte que des SELECT (`mode=ro`).

## Licences (vérifier avant toute redistribution)

- STEPBible-Data (TVTMS, TAHOT, TAGNT, TBESH/TBESG, TEGMC/TEHMC, TIPNR) : **CC BY 4.0** — créditer « STEP Bible, www.STEPBible.org ».
- MorphGNT/SBLGNT : morphologie **CC BY-SA 4.0**, texte SBLGNT sous **EULA SBLGNT**.
- eBible.org : licence **par traduction** (voir `metadata/licences.tsv` et `metadata/licenses/*.htm`) ; KJV = domaine public, LSG 1910 = domaine public (la plupart des juridictions).
- SWORD/CrossWire modules : licence **par module** (champ `License` dans les `.conf` de `mods.d.tar.gz`).
- USFM (Paratext) : le **format** est ouvert (usfm.bible) ; les fichiers USFM de traductions sous copyright ne sont distribués que via Paratext aux utilisateurs licenciés — utiliser eBible.org / Door43 pour les textes libres.
