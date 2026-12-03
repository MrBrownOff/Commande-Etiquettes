#!/usr/bin/env python3
"""Controle de coherence des formats d'etiquettes.

Le format affiche sur les fiches vient du dossier ou le fichier est range
(public/labels*/3_25 = 2 x 3,25 po, public/labels*/2_25 = 2 x 2,25 po). Ce script
verifie que ce classement est fiable :

  1. La TrimBox de chaque PDF correspond au format de son dossier (tolerance 0,05 po,
     la meme que src/utils/detectLabelCategory.ts).
  2. Le suffixe _2-25 / _3-25 du nom correspond au dossier.
  3. Aucune reference n'existe dans les deux dossiers de format.
  4. Aucun fichier d'etiquette n'est reste a plat dans labels/ ou labels-pdf/.

Avertissements (sans echec) : PDF sans TrimBox explicite, PDF sans JPG, JPG sans PDF.
Code de sortie : 0 si tout est coherent, 1 s'il y a au moins une erreur.

Usage : python3 scripts/check_label_formats.py [dossier_public]   (necessite : pip install pypdf)
        dossier_public contient labels/ et labels-pdf/ (par defaut : public/ du depot).
"""
import re
import sys
from pathlib import Path

try:
    from pypdf import PdfReader
except ImportError:
    sys.exit("pypdf est requis : pip install pypdf")

# Dossier "public" : premier argument, sinon celui du depot.
PUBLIC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "public"
PT_PER_IN = 72
TOLERANCE_IN = 0.05
# dossier -> (largeur po, hauteur po, libelle)
FORMATS = {"2_25": (2.0, 2.25, "2 x 2,25 po"), "3_25": (2.0, 3.25, "2 x 3,25 po")}
SUFFIX_RE = re.compile(r"_(2|3)-25$")
SUFFIX_FOLDER = {"2": "2_25", "3": "3_25"}

errors, warnings = [], []


def files(kind, ext):
    """{(dossier de format, reference): chemin} pour public/<kind>/<format>/*.<ext>."""
    found = {}
    for fmt in FORMATS:
        folder = PUBLIC / kind / fmt
        if not folder.is_dir():
            continue
        for p in sorted(folder.iterdir()):
            if p.suffix.lower() == f".{ext}":
                found[(fmt, p.stem)] = p
    return found


pdfs = files("labels-pdf", "pdf")
jpgs = files("labels", "jpg")

if not pdfs and not jpgs:
    errors.append(f"Aucun fichier trouve dans {PUBLIC} (attendu : labels/ et labels-pdf/ avec sous-dossiers 2_25 et 3_25)")

# 4. fichiers a plat
for kind, ext in (("labels", "jpg"), ("labels-pdf", "pdf")):
    for p in sorted((PUBLIC / kind).glob(f"*.{ext}")):
        errors.append(f"Fichier a plat (a ranger dans {kind}/2_25 ou {kind}/3_25) : {kind}/{p.name}")

# 1. TrimBox des PDF vs dossier
for (fmt, ref), path in pdfs.items():
    w_in, h_in, label = FORMATS[fmt]
    rel = path.relative_to(PUBLIC)
    try:
        page = PdfReader(str(path)).pages[0]
    except Exception as exc:  # PDF illisible
        errors.append(f"PDF illisible : {rel} ({exc})")
        continue
    if "/TrimBox" not in page:
        warnings.append(f"Pas de TrimBox explicite (MediaBox utilisee) : {rel}")
    tb = page.trimbox
    w, h = float(tb.width) / PT_PER_IN, float(tb.height) / PT_PER_IN
    if abs(w - w_in) > TOLERANCE_IN or abs(h - h_in) > TOLERANCE_IN:
        errors.append(
            f"Format incoherent : {rel} est range en {label} mais sa TrimBox mesure "
            f"{w:.3f} x {h:.3f} po"
        )

# 2. suffixe vs dossier
for kind_files in (pdfs, jpgs):
    for (fmt, ref), path in kind_files.items():
        m = SUFFIX_RE.search(ref)
        if m and SUFFIX_FOLDER[m.group(1)] != fmt:
            errors.append(f"Suffixe incoherent : {path.relative_to(PUBLIC)} (le suffixe annonce {SUFFIX_FOLDER[m.group(1)]})")

# 3. reference presente dans les deux dossiers
by_ref = {}
for (fmt, ref) in list(pdfs) + list(jpgs):
    by_ref.setdefault(ref, set()).add(fmt)
for ref, fmts in sorted(by_ref.items()):
    if len(fmts) > 1:
        errors.append(f"Reference presente dans 2 dossiers de format ({', '.join(sorted(fmts))}) : {ref}")

# avertissements de couverture
pdf_keys, jpg_keys = set(pdfs), set(jpgs)
for fmt, ref in sorted(pdf_keys - jpg_keys):
    warnings.append(f"PDF sans JPG : labels-pdf/{fmt}/{ref}.pdf")
jpg_only = sorted(jpg_keys - pdf_keys)
if jpg_only:
    warnings.append(
        f"{len(jpg_only)} JPG sans PDF : leur format vient du dossier et ne peut pas etre verifie "
        "avec une TrimBox"
    )

print(f"{len(pdfs)} PDF et {len(jpgs)} JPG examines.")
for w in warnings:
    print(f"AVERTISSEMENT  {w}")
for e in errors:
    print(f"ERREUR         {e}")
if errors:
    print(f"\nECHEC : {len(errors)} erreur(s).")
    sys.exit(1)
print("\nOK : les dossiers de format correspondent aux TrimBox des PDF.")
