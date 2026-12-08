# Renderizador de reels de Mira Tu Plan

Genera reels verticales 1080x1920 a 30 fps con la marca (azul #1652F0, verde #00C26E, logo ojo con check, fuente Outfit).

1. `sh preparar_fuentes.sh` (una vez por sesión: necesita npm y fonttools).
2. `reel.py` tiene las piezas: `lines()`, `chip_img()`, `circle_num()`, `El`, `Scene`, `end_card()`, `build()`.
3. `scripts.py` tiene los 3 reels de la semana 1 como ejemplo:
   - `python3 scripts.py stills` dibuja el último cuadro de cada escena en `stills/` para revisarlos.
   - `python3 scripts.py render` genera los mp4 en `out/`.

Zona segura: el texto va entre y=380 y y≈1450; abajo queda libre para la interfaz de Instagram. Los reels salen sin audio: el audio en tendencia se agrega en Instagram.
