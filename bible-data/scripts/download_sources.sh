#!/bin/sh
# Download the public Bible data sources used by this project.
# Run on YOUR machine (this sandbox blocks curl). Licenses vary per item: check before redistribution.
set -eu
OUT="${1:-./data-downloads}"
mkdir -p "$OUT"

# 1) CrossWire SWORD modules (raw zips, one per module) + module catalog (mods.d with .conf incl. License)
CW="https://www.crosswire.org/ftpmirror/pub/sword/packages/rawzip"
MODS="KJV KJVA SBLGNT MorphGNT OSHB NHEB LXX Tisch TR Byz FreSegond1910 FreLSN1872 FreJND FreCrampon FreVulgGlaire LXXGiguet TSK StrongsGreek StrongsHebrew FreStrongsGreek"
for m in $MODS; do
  echo "== $m"; wget -q -c "$CW/$m.zip" -O "$OUT/sword-$m.zip" || echo "  (skip $m)"
done
wget -q -c "https://www.crosswire.org/ftpmirror/pub/sword/raw/mods.d.tar.gz" -O "$OUT/sword-mods.d.tar.gz" || true
# full module list: https://www.crosswire.org/ftpmirror/pub/sword/packages/rawzip/ (HTTP index)
# alternative: SWORD CLI  -> apt install libsword-utils ; installmgr -init ; installmgr -r CrossWire ; installmgr -ri KJV ; diatheke -b KJV -k Jn 1:1

# 2) eBible.org: one USFM/OSIS zip per translation; list at https://ebible.org/Scriptures/ (ids like eng-kjv2006, fra-lsg, grc-tisch)
EB="https://ebible.org/Scriptures"
for id in eng-kjv2006 fra-lsg fra-cje grc-tisch grc-sblgnt heb-wlc; do
  echo "== $id usfm"; wget -q -c "$EB/${id}_usfm.zip" -O "$OUT/ebible-${id}_usfm.zip" || echo "  (skip $id)"
done
# file directory index: https://ebible.org/scriptures/dir.php

# 3) GitHub datasets
git clone --depth 1 https://github.com/STEPBible/STEPBible-Data "$OUT/STEPBible-Data"          # CC BY 4.0 (TVTMS, TAHOT, TAGNT, TBESH/TBESG, TEGMC/TEHMC, TIPNR, OSIS Sword modules)
git clone --depth 1 https://github.com/morphgnt/sblgnt "$OUT/sblgnt"                              # morphology CC BY-SA 4.0, text SBLGNT EULA
git clone --depth 1 https://github.com/BibleNLP/ebible "$OUT/ebible-corpus"                      # aligned multilingual corpus + metadata/licenses
git clone --depth 1 https://github.com/openscriptures/morphhb "$OUT/morphhb"                      # Open Scriptures Hebrew Bible (see repo LICENSE)

# 4) USFM format specification (the Paratext markup): https://usfm.bible/  (markers per version)
# Paratext itself: https://paratext.org ; translation registry: https://registry.paratext.org
# USFM files of copyrighted translations are distributed inside Paratext to licensed users only;
# for free USFM use eBible.org / Door43 (git.door43.org, CC BY-SA 4.0) / unfoldingWord mirrors.

echo "done -> $OUT"
