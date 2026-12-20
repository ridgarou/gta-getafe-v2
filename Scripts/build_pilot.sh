#!/usr/bin/env bash
# Ubuntu x64 estándar, Python 3.12 y 3.13 (Blender), Node 24, Chrome/Chromium y checkout limpio.
set -euo pipefail

python -m pip install --disable-pip-version-check --only-binary=:all: --require-hashes \
  -r WorldBuilder/requirements.txt -r Viewer/test/requirements.txt
npm ci --prefix Viewer --ignore-scripts --no-audit --no-fund

echo "::group::Inventario y generación del Centro"
python -m Tools.AssetManagement fetch --snapshot
python -m Tools.AssetManagement install
python -m WorldBuilder process
python -m WorldBuilder report
python -m WorldBuilder generate
python -m WorldBuilder verify
echo "::endgroup::"

echo "::group::Validación de malla y navegación"
npm run validate --prefix Viewer
npm run walk --prefix Viewer
node Viewer/test/north.mjs
npm run build --prefix Viewer
echo "::endgroup::"

echo "::group::Apertura directa desde disco, controles y recuperación sin red"
python -u Viewer/test/smoke.py .world/viewer/Getafe-Centro.html --file --out .world/shots-final
python -u Viewer/test/smoke.py .world/viewer/Getafe-Centro.html --file --mobile --out .world/shots-final
cat .world/shots-final/{,mobile-}smoke.json
echo
echo "::endgroup::"

echo "::group::Comparar el GLB publicado con el nuevo en ocho cámaras fijas"
bash Tools/Blender/compare.sh
echo "::endgroup::"

echo "::group::Empaquetado de la región, el visor, las fuentes y las vistas"
python -m Tools.Packaging build --gallery --output .world/release
python -m Tools.Packaging verify --output .world/release
(
  cd .world/release
  sha256sum -c SHA256SUMS.txt
)
echo "::endgroup::"

echo "::group::Prueba de instalación y recuperación sin proveedores"
python .world/release/getafe.py install --dir .world/release --target .world/installed-test
python .world/release/getafe.py install --dir .world/release --target .world/installed-test
installed=.world/installed-test/v0.1.0-alpha.2
python -m WorldBuilder download --work .world/restore --offline --sources "$installed/Getafe-Fuentes"
python -m WorldBuilder verify --folder "$installed/Getafe-Mapa"
cmp "$installed/Getafe-Centro.html" .world/viewer/Getafe-Centro.html
cmp "$installed/Getafe-Mapa/scene.glb" .world/output/getafe-centro/scene.glb
python Viewer/test/postcards.py "$installed" --file
python Viewer/test/compare.py "$installed/Getafe-Vistas" --file
echo "::endgroup::"
