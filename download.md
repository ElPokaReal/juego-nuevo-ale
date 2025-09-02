# Download Pack (16×16 pixel launcher)

Descarga estos recursos (CC0/MIT) y guárdalos con los nombres exactos para que el launcher funcione offline.

## Directorios a crear

- `web/assets/img/`
- `web/assets/textures/`
- `web/assets/fonts/`

---

## Fondos / Parallax (pixel, suaves para launcher)

- Parallax montañas (CC0)
  - URL: https://opengameart.org/content/pixel-art-mountains-parallax
  - Guardar capas seleccionadas como:
    - `web/assets/img/bg-mountains-layer1.png`
    - `web/assets/img/bg-mountains-layer2.png`
    - `web/assets/img/bg-mountains-layer3.png`

- Parallax bosque (alternativa, CC0)
  - URL: https://opengameart.org/content/parallax-background-forest-pixel-art
  - Guardar capas como:
    - `web/assets/img/bg-forest-1.png`
    - `web/assets/img/bg-forest-2.png`
    - `web/assets/img/bg-forest-3.png`

- Cielo/nubes (tile 16×16)
  - URL: https://kenney.nl/assets/pattern-pack-pixel
  - Elegir un tile tipo nubes/cielo de 16×16 (o 8×8 reescalado a 16×16) y guardar como:
    - `web/assets/img/clouds.png`

- Suelo/campo (tile 16×16)
  - URL: https://kenney.nl/assets/pattern-pack-pixel
  - Elegir un tile de tierra/pasto 16×16 y guardar como:
    - `web/assets/img/crops.png`

---

## Texturas UI (sutiles, 16×16)

- Textura “lienzo/tejido” (pixel, 16×16)
  - URL: https://kenney.nl/assets/pattern-pack-pixel
  - Guardar como:
    - `web/assets/textures/linen.png`

- Madera (opcional, 16×16)
  - URL (colección CC0 con varios tiles): https://opengameart.org/content/cc0-tiles-tilesets
  - Guardar como:
    - `web/assets/textures/wood.png`

---

## Decorativos (opcionales, 16×16)

- Granero (barn, 16×16)
  - URL (colección CC0, recortar sprite a 16×16): https://opengameart.org/content/cc0-tiles-tilesets
  - Guardar como:
    - `web/assets/img/barn.png`

- Paca de heno (16×16)
  - URL (colección CC0, buscar “hay”): https://opengameart.org/content/cc0-tiles-tilesets
  - Guardar como:
    - `web/assets/img/hay-bale.png`

---

## Iconos UI estilo pixel (MIT)

- Repositorio Pixelarticons (MIT): https://github.com/halfmage/pixelarticons
  - Gear (settings): https://raw.githubusercontent.com/halfmage/pixelarticons/master/svg/gear.svg
    - Guardar: `web/assets/img/gear.svg`
  - Close (X): https://raw.githubusercontent.com/halfmage/pixelarticons/master/svg/close.svg
    - Guardar: `web/assets/img/close.svg`

---

## Fuentes offline (WOFF2)

- Ranchers (títulos)
  - URL: https://gwfh.mranftl.com/fonts/ranchers?subsets=latin
  - Guardar: `web/assets/fonts/ranchers-latin-400-normal.woff2`

- Nunito (UI 400/700)
  - URL: https://gwfh.mranftl.com/fonts/nunito?subsets=latin
  - Guardar:
    - `web/assets/fonts/nunito-latin-400-normal.woff2`
    - `web/assets/fonts/nunito-latin-700-normal.woff2`

---

## Notas de integración (lo haré cuando confirmes descargas)

- Configuraré `@font-face` en `web/styles.css` para usar las fuentes locales.
- Aplicaré tiles 16×16 con `image-rendering: pixelated;` y `background-size: 16px 16px;`.
- Ajustaré parallax (capas de montañas/bosque) y priorizaré una ambientación tranquila para el launcher.
- Cambiaré iconos a `.svg` pixel y ajusto tamaños para nitidez.
