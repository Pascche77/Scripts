# Sources téléchargeables (URLs vérifiées) et licences

## 1. STEPBible — TVTMS et jeux de données taggés (CC BY 4.0)

- Dépôt GitHub : `https://github.com/STEPBible/STEPBible-Data` (~750 Mo, fichiers TSV tabulés)
  - `Versification/TVTMS ….txt` — **TVTMS** : correspondances de versification Eng/Heb/Lat/Grk (SourceRef ↔ StandardRef) → table `correspondences` (type `versification`)
  - `Translators Amalgamated OT+NT/TAHOT *.txt` — hébreu OT taggé (Leningrad/OpenScriptures) : forme, translittération, traduction, dStrong, morphologie → table `units_analysis`
  - `Translators Amalgamated OT+NT/TAGNT *.txt` — grec NT taggé (NA27/28, TR, SBL, WH, Byz, Treg) : forme, glose, dStrong=Robinson, lemme, variantes
  - `Lexicons/TBESH… TBESG… TFLSJ…` — lexiques par numéro Strong étendu → table `lexicon`
  - `Morphology codes/TEHMC… TEGMC…` — expansion des codes morpho → table `morphology_codes`
  - `Proper Nouns/TIPNR…` — noms propres individualisés avec toutes leurs références (réseau de personnes/lieux)
  - `Tagged-Bibles/` — traductions taggées par Strong (ex. TTESV)
- Modules OSIS pour logiciels SWORD : `https://public.modules.stepbible.org/packages`
- Site : `https://stepbible.org` — licence **CC BY 4.0**, créditer « STEP Bible ».

## 2. CrossWire SWORD

- Index des modules (un zip brut par module) : `https://www.crosswire.org/ftpmirror/pub/sword/packages/rawzip/`
  utiles ici : `KJV.zip KJVA.zip SBLGNT.zip MorphGNT.zip OSHB.zip NHEB.zip LXX.zip Tisch.zip TR.zip Byz.zip FreSegond1910.zip FreLSN1872.zip FreJND.zip FreCrampon.zip TSK.zip StrongsGreek.zip StrongsHebrew.zip`
  (`TSK.zip` = *Treasury of Scripture Knowledge* : renvois de marge verset→verset → `correspondences` type `cross_reference`)
- Catalogue des modules (`.conf` avec champ `License`) : `https://www.crosswire.org/ftpmirror/pub/sword/raw/mods.d.tar.gz`
- Dépôts beta/affiliés : `…/pub/sword/betapackages/rawzip`, autres dépôts listés sur `https://wiki.crosswire.org/Official_and_Affiliated_Module_Repositories`
- En ligne de commande : `apt install libsword-utils` puis `installmgr -init`, `installmgr -r CrossWire`, `installmgr -ri KJV`, `diatheke -b KJV -k Jn 1:1`
- Licence **par module** (champ License du .conf).

## 3. eBible.org — USFM/OSIS par traduction + corpus parallèle

- Liste des traductions : `https://ebible.org/Scriptures/` ; répertoire des fichiers : `https://ebible.org/scriptures/dir.php`
- Zip USFM par traduction (motif) : `https://ebible.org/Scriptures/<id>_usfm.zip` avec ids ex. `eng-kjv2006`, `fra-lsg`, `fra-cje`, `grc-tisch`, `grc-sblgnt`, `heb-wlc` (aussi `_osis.zip`, `_usfx.zip`…)
- Corpus parallèle multilingue aligné (ligne N = même index de verset dans tous les fichiers, 41 899 lignes) + métadonnées + licences : `https://github.com/BibleNLP/ebible` (`corpus/<lang>-<id>.txt`, `metadata/translations.csv`, `metadata/licences.tsv`, `metadata/licenses/*.htm`, `vrs_diffs.yaml`)
- Licence **par traduction** — voir `metadata/licenses` (KJV domaine public ; LSG domaine public ; la plupart des autres = copyright, redistributable avec restrictions).

## 4. Paratext / USFM

- Spécification du format USFM (marqueurs par version) : `https://usfm.bible/`
- Paratext : `https://paratext.org` ; registre des traductions : `https://registry.paratext.org`
- Les fichiers **USFM des traductions sous copyright sont distribués par Paratext à ses utilisateurs licenciés** (pas de téléchargement public) ; pour des USFM libres : eBible.org (ci-dessus), Door43 `https://git.door43.org` (CC BY-SA 4.0), miroirs unfoldingWord.

## 5. Textes originaux avec morphologie

- Grec NT SBLGNT + MorphGNT : `https://github.com/morphgnt/sblgnt` (morphologie CC BY-SA 4.0 ; texte sous EULA SBLGNT `http://sblgnt.com/license/`)
- Hébreu OT Open Scriptures (morphhb / OSHB, Westminster-like) : `https://github.com/openscriptures/morphhb` (voir LICENSE du dépôt) — aussi présent comme module SWORD `OSHB.zip`
- Grec LXX : module SWORD `LXX.zip`, `FreLXXGiguet.zip` ; Vulgate : `FreVulgGlaire.zip`, `Vulg.zip` ; Textus Receptus : `TR.zip`, `Byz.zip`.

## 6. Script

`scripts/download_sources.sh <dir>` regroupe les téléchargements wget/git ci-dessus (à exécuter sur votre machine ; le bac à sable bloque curl).
