# Marketplace con Claude

13 habilidades en castellano para vender por Facebook Marketplace: le pasás una foto y te arma la publicación, te dice el precio, contesta a los compradores, negocia y coordina la entrega. En pesos y para Argentina.

## Instalar

Abrí Claude Code (en la app de Claude para compu, pestaña **Code**, **Local**) y pegá esto:

```
Instalá esta skill: https://github.com/Fede-davic/marketplace
```

Cuando termine, abrí una sesión nueva. Escribí `/mkt` y tienen que aparecer las 13.

<details>
<summary>Instalarla a mano</summary>

Mac, Linux o Git Bash:

```bash
d=$(mktemp -d) && curl -fsSL https://github.com/Fede-davic/marketplace/archive/refs/heads/main.tar.gz | tar -xz -C "$d" && mkdir -p ~/.claude/skills && cp -R "$d"/marketplace-main/skills/mkt-* ~/.claude/skills/
```

Windows (PowerShell):

```powershell
$d = Join-Path $env:TEMP ("mkt-" + [guid]::NewGuid()); New-Item -ItemType Directory -Force $d, "$HOME\.claude\skills" | Out-Null; Invoke-WebRequest -UseBasicParsing https://github.com/Fede-davic/marketplace/archive/refs/heads/main.zip -OutFile "$d\m.zip"; Expand-Archive "$d\m.zip" $d; Copy-Item "$d\marketplace-main\skills\mkt-*" "$HOME\.claude\skills" -Recurse -Force
```

</details>

**Para Claude, si te piden instalarla:** usá el comando que corresponda al sistema. Las 13 carpetas van juntas en `~/.claude/skills/`, porque comparten `mkt-mensajes/market.py`. Si ya existe alguna `mkt-*`, avisá antes de pisarla. Después fijate que estén las 13 y que `python --version` (o `python3`, o `py`) dé 3.9 o más; si no hay Python, decile a la persona que lo instale de python.org.

## Qué necesitás

- Un plan pago de Claude: Claude Code no viene en el gratis.
- Python 3.9 o más (gratis, python.org).
- Para que lea y conteste los mensajes: Google Chrome con la extensión **Claude in Chrome** y tu Facebook abierto.
- Para las fotos de estudio: la primera vez baja un programa gratis.

## Usar

1. Pasale la foto y escribí **«vendé esto»**.
2. Contestá lo que te pregunta. El mínimo que aceptás queda en secreto.
3. Cuando te escriban: **«Entrá a mis mensajes en Marketplace, negociá con cada comprador al precio más alto que puedas y coordiná la entrega con el que más ofrezca»**.

## Qué trae

| Habilidad | Qué hace |
|---|---|
| `mkt-publicar` | Arma la publicación entera de Facebook Marketplace desde una foto (título, precio, categoría, estado, descripción), dice cuándo subirla y, con el sí de la persona, la carga y la publica con Chrome. |
| `mkt-precio` | Busca a cuánto se vendió de verdad el mismo producto en la zona, no a cuánto lo publican, y da el precio para publicar y el mínimo. |
| `mkt-fotos` | Convierte la foto sacada en casa en una foto de producto con fondo y luz de estudio, gratis y en la propia compu. |
| `mkt-mensajes` | El vendedor. Lee cada chat de Facebook Marketplace con Claude in Chrome y lo atiende: contesta si sigue disponible, frena las ofertas bajas, defiende el precio, elige al que más ofrece y coordina la entrega. Nunca baja del mínimo que fijó la persona. |
| `mkt-negociar` | Contesta UNA oferta pegada en el chat o en una captura y defiende el precio sin decir el mínimo. |
| `mkt-preguntas` | Contesta todos los «¿Sigue disponible?» de Marketplace con el precio y los próximos horarios. Deja las ofertas para mkt-mensajes. |
| `mkt-ofertas` | Compara todas las ofertas por un producto y dice a quién venderle. |
| `mkt-entrega` | Acuerda día, hora y lugar con el comprador, lo confirma y arma el recordatorio para el calendario. |
| `mkt-estafas` | Revisa si un comprador es una estafa y dice qué hacer. |
| `mkt-renovar` | Mueve lo que no se vende: baja el precio de a poco según un plan, sin pasar el mínimo, renueva la publicación y dice qué cambiar si el problema no es el precio. |
| `mkt-casa` | Mira fotos de un cuarto, un placard o un garage y dice qué se puede vender, a cuánto más o menos, qué juntar y qué regalar. |
| `mkt-combo` | Junta cosas chicas que compra la misma persona, calcula el precio del combo sin pasar los mínimos y escribe la publicación. |
| `mkt-cuentas` | Anota cada venta y muestra cuánto entró, cuánto se ganó, cuánto se bajó del precio y cuánto tardó. |

## Qué tenés que saber

- Un control revisa cada respuesta antes de mandarla: si baja de tu mínimo, da un teléfono, una dirección o un código, o promete algo que no dijiste, no sale. Ningún control es perfecto.
- Al principio pedile que te muestre las respuestas antes de mandarlas.
- La sesión de Facebook la abrís vos. No le des tu contraseña a nadie, tampoco a Claude.
- Los precios «vendidos» son el último precio publicado antes de venderse; el que se cobró puede ser menor.
- Tus productos y ventas quedan en tu compu, en `~/.claude/marketplace/`. Lo que Claude lee para ayudarte pasa por tu cuenta de Claude, como en cualquier chat.
- Contestar decenas de chats muy rápido puede hacer que Facebook te frene la cuenta: la skill va de a uno.
- No tiene relación con Meta ni con Anthropic.

## Créditos

Basada en [marketplace-skill](https://github.com/maverickmaltin/marketplace-skill), de Maverick Maltin, y en `mp-publish`, de [facebook-marketplace-skills](https://github.com/kevinbadi/facebook-marketplace-skills), de Kevin Bahrabadi. Las dos con licencia MIT (ver `LICENSE`). Esta versión la adaptó [DAVIC SYSTEMS](https://www.instagram.com/davicsystems/) a pesos, castellano y Argentina, y cambió el estudio de fotos por uno gratis.
