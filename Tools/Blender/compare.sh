#!/usr/bin/env bash
# Ejecutar en la raíz sobre una región pública completa. La caché de Blender es independiente.
set -euo pipefail

prior=v0.1.0-alpha.1
manifest=0002be7e899f8c43db1d06011b29915aef80e2e3dea0b5d8ea3d5eff185cc650
work=${1:-.world}
root="$work/comparison"
now="$work/output/getafe-centro/scene.glb"
test -f "$now"
mkdir -p "$root"
if [[ -e "$root/Antes" || -e "$root/Blender" ]]; then
  echo "Conserva las comparaciones existentes y utiliza otra carpeta de trabajo." >&2
  exit 1
fi

options=(--version "$prior" --dir "$root/cache" --manifest-sha256 "$manifest" --packages mapa)
python Tools/Packaging/getafe.py fetch "${options[@]}"
python Tools/Packaging/getafe.py install "${options[@]}" --target "$root/installed"
previous="$root/installed/$prior/Getafe-Mapa/scene.glb"

python3.13 -m venv "$root/env"
renderer="$root/env/bin/python"
"$renderer" -m pip install --disable-pip-version-check --only-binary=:all: --require-hashes -r Tools/Blender/requirements.txt
"$renderer" -m pip check
views=(portada esquina lateral cruce eje hacia-plaza soportales jardines acceso-teatro auditorio cultura estacion)
settings=(--width 1440 --samples 14 --views "${views[@]}")
"$renderer" -u Tools/Blender/inspect_scene.py -- "$previous" --out "$root/Antes" "${settings[@]}"
"$renderer" -u Tools/Blender/inspect_scene.py -- "$now" --out "$root/Blender" "${settings[@]}"
