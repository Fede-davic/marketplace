---
name: mkt-entrega
description: "Acuerda día, hora y lugar con el comprador, lo confirma y arma el recordatorio para el calendario. Usar con «coordiná la entrega», «¿cuándo puede venir?», «¿qué entregas tengo?», «no vino»."
---

# Entrega

**Herramienta:** `python -I "${CLAUDE_SKILL_DIR}/../mkt-mensajes/market.py"` (abajo, `market.py`). Si `${CLAUDE_SKILL_DIR}` no viene completo, usá `"$HOME/.claude/skills/mkt-mensajes/market.py"` (con `$HOME`, no con `~`). Si `python` no existe, probá `python3` o `py`. Sus paneles salen en inglés: a la persona le contás el resultado en castellano, corto y sin nombres de comandos.

```bash
market.py slots        # próximos horarios libres
market.py deals        # tratos y entregas
market.py pickup --item "Mouse" --buyer "Ana" --when "2026-12-28 18:30" --price 45.000
```

1. **Con el comprador en el chat:** anotalo en `inbox.json` con `wants` en `pickup` (o `yes`), el precio acordado en `agreed` y la hora en `time`. `plan` dice PICKUP (el horario sirve) o PICKUP_TIMES (ofrecé los que da). `check`, mandar con el sí, `sent`.
2. **Si ya lo arregló la persona** por su cuenta, alcanza con `pickup`. Con `--where` se cambia el lugar.
3. **Calendario:** con Google Calendar conectado, creá el evento en el calendario de la persona, sin invitar al comprador. Si no, decile dónde quedó el archivo `.ics`: con doble clic se agrega.
4. **La primera vez, decile:** de día y en un lugar con gente. La plata, en la mano o acreditada en SU app antes de entregar. Un comprobante no alcanza.
5. **Cosas grandes que se retiran en la casa:** la dirección la manda la persona, con la hora ya acordada, y mejor si no está sola.

Se vendió → `mkt-cuentas`. No vino → `market.py fell-through "Mouse"` lo libera y muestra los que quedaron de reserva.
