---
name: mkt-fotos
description: "Convierte la foto sacada en casa en una foto de producto con fondo de estudio, gratis y en la propia compu, sin tocar el producto. Usar con «mejorá la foto», «foto profesional», «cambiale el fondo»."
---

# Fotos

El producto no se toca: ni rayones, ni color, ni logos. Cambia el fondo y nada más. Si tiene una falla, se tiene que seguir viendo.

1. Elegí la foto donde se ve entero, nítido y sin nada adelante. Con varias cosas juntas (receptor, cable, combo) no uses el recorte: queda solo la más grande. HEIC del iPhone: pedila en JPG. Si ninguna sirve, pedí otra: de costado, un poco desde arriba, con luz de ventana. Si no hay archivo (la foto está pegada en el chat), pedile que la guarde en la carpeta.
2. La primera vez pedí permiso para instalar unos programas gratis: `python -m pip install "rembg[cpu]" pillow numpy`. Tarda unos minutos y baja un modelo.
3. `python "${CLAUDE_SKILL_DIR}/scripts/estudio.py" FOTO SALIDA.jpg` (`--claro` para fondo claro).
4. Mirá el resultado al lado del original: mismo producto, mismos logos, cada marca en su lugar, nada cortado ni agregado, sin borde del fondo viejo. Si algo falla, no se usa: decilo y probá con otra foto.
5. En la publicación va primero la de estudio y después TODAS las reales, con las fallas de cerca. Sugerí la línea «La primera foto tiene el fondo editado; las demás son como están».
