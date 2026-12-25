#!/usr/bin/env bash
# Genera las figuras y los dos PDF del libro. Requiere Python (requirements.txt) y LaTeX:
#   Debian/Ubuntu: texlive-latex-recommended texlive-latex-extra texlive-fonts-recommended texlive-lang-spanish lmodern
set -euo pipefail
cd "$(dirname "$0")"
python code/figuras_hle.py > /dev/null
python code/figuras_hle.py es > /dev/null
python code/verificar.py | tee verificacion.txt
if grep -q FAIL verificacion.txt; then echo "Alguna comprobación numérica falló" >&2; exit 1; fi
for doc in main main_es; do
  for i in 1 2 3; do pdflatex -interaction=nonstopmode -halt-on-error "$doc" > /dev/null || { tail -40 "$doc.log"; exit 1; }; done
  if grep -E "undefined (references|citations)|(Reference|Citation) .* undefined" "$doc.log"; then exit 1; fi
done
mv main.pdf Lectures_in_Housing_and_Labor_Economics.pdf
mv main_es.pdf Lecciones_de_Economia_de_la_Vivienda_y_del_Trabajo.pdf
