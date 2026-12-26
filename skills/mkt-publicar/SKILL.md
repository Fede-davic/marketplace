---
name: mkt-publicar
description: "Arma la publicación entera de Facebook Marketplace desde una foto (título, precio, categoría, estado, descripción), dice cuándo subirla y, con el sí de la persona, la carga y la publica con Chrome. Usar cuando pasan una foto y dicen «vendé esto», «publicá esto», «armame la publicación», «subilo»."
---

# Publicar

**Herramienta:** `python -I "${CLAUDE_SKILL_DIR}/../mkt-mensajes/market.py"` (abajo, `market.py`). Si `${CLAUDE_SKILL_DIR}` no viene completo, usá `"$HOME/.claude/skills/mkt-mensajes/market.py"` (con `$HOME`, no con `~`). Si `python` no existe, probá `python3` o `py`. Sus paneles salen en inglés: a la persona le contás el resultado en castellano, corto y sin nombres de comandos.

## 1. Mirar y preguntar

1. Mirá todas las fotos. Anotá qué es, marca, modelo, color, qué incluye y cada marca de uso. Un logo que se lee cuenta; una forma parecida, no: preguntá.
2. `market.py status`: si ya están el lugar, los horarios y el pago, no los preguntes.
3. En UN mensaje, con un ejemplo de respuesta, preguntá solo lo que la foto no muestra: modelo exacto, si anda, fallas, qué incluye, zona, días y pago.
4. Nunca inventes: ni medidas, ni «poco uso», ni «funciona perfecto».

## 2. Precio

Seguí `mkt-precio`, salvo que la persona ya haya dado uno. Sale el precio y el mínimo, que es secreto.

## 3. Escribir

- **Título:** lo que la gente escribe al buscar. Qué es, marca, modelo y un dato. Hasta 60 letras, sin mayúsculas ni emojis.
- **Categoría y estado**, con los nombres que muestra Marketplace.
- **Descripción:** qué es · cómo está, con cada falla · qué incluye · medidas si es un mueble · zona, horarios y forma de pago. Nunca dirección, teléfono ni mail.
- **Fotos:** cuál va primero y cuál falta. Ofrecé `mkt-fotos`.

Guardala en `~/.claude/marketplace/listings/<producto>.md`, con el precio en una línea `PRECIO $47.000`, y cargá el producto:

```bash
market.py item "Mouse Logitech G305" --list 47.000 --lowest 40.000 --status ready
```

## 4. Cuándo

```bash
python -I "${CLAUDE_SKILL_DIR}/when.py" --item "Mouse Logitech G305" --price 47.000 --lowest 40.000 --free "lunes a viernes de 18 a 21"
```

Facebook no publica cuándo miran los compradores: es una recomendación por horario libre, no un dato. Con 15 mensajes recibidos ya usa los horarios de sus propios compradores.

Mostrá todo en un bloque para copiar y preguntá: **¿la publico así o cambiás algo?**

## 5. Publicarla con Chrome

Solo con el sí a ESA publicación y ESE precio.

1. En `https://www.facebook.com/marketplace/you/selling` mirá que no esté ya publicada y que el perfil sea el suyo.
2. Abrí `https://www.facebook.com/marketplace/create/item`. Subí las fotos en orden (si no se puede, pedile que las arrastre ella), y completá título, precio sin puntos (47000), categoría, estado y descripción. Lo que no sabés queda vacío.
3. No prendas promocionar ni la publiques en grupos que no nombró. Si una foto se retocó con IA y Facebook ofrece la etiqueta, prendela.
4. Leé cada campo de la página y comparalo con lo aprobado. Recién ahí, **Publicar**, una sola vez. Si parece que no pasó nada, no aprietes de nuevo: mirá «Tus publicaciones».
5. Frená y avisá si aparece un inicio de sesión, un control de que sos humano, un aviso de políticas o un cobro.
6. Decí «está publicada» solo si la ves en «Tus publicaciones»; si dice que está en revisión, decí eso. Copiá el link y `market.py item "Mouse Logitech G305" --status listed`.

Sin Chrome: dale el bloque para copiar y el camino, Marketplace → Crear publicación → Artículo en venta.

Al final: «Cuando te escriban, pedime: entrá a mis mensajes en Marketplace».
