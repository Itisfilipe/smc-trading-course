# Checklists Operativos

Manual SMC / ICT  ·  Español  ·  D.1–D.8

Para estudio, replay y sesión en vivo. Usa D.3 (Playbook 1 · Order Block), D.4 (Playbook 2 · FVG / iFVG) o D.5 (Playbook 3 · Modelo ICT 2022) según tu modelo operativo.

- **Fecha:** …
- **Mercado y sesión:** …
- **Zona horaria:** …

## D.1 Pre-mercado (5–10 min)

- [ ] Checklist de preparación listo (sin vetos).
- [ ] Plan de trading y límites leídos.
- [ ] Calendario, noticias y feriados revisados en el huso del activo.
- [ ] Mapa del gráfico listo (Prep B).
- [ ] Escenarios escritos: principal, alternativo y quedarse fuera.
- [ ] Bloqueo automático de plataforma activado.
- [ ] Decidí conscientemente operar hoy.

## D.2 Ficha opcional de contexto

### HTF (H4 / M15)

- [ ] Liquidez clave marcada (M, W, D, H4, M15).
- [ ] Ciclo IRL ↔ ERL claro.
- [ ] Última ruptura HTF a favor.
- [ ] POI de HTF (OB, FVG o Breaker).
- [ ] OTE en H4 / M15 (confluencia).

### LTF (M5 / M1)

- [ ] Liquidez de la sesión identificada.
- [ ] Liquidez local / sweep claro.
- [ ] IRL y ERL en M5.
- [ ] CHoCH o BOS confirmado en LTF.
- [ ] Zona limpia de reacción (OB, FVG o Breaker).
- [ ] OTE en LTF.
- [ ] Setup completo de mi playbook.

---

## D.3 Playbook 1 · Order Block (B3 IND / WIN · BRT)

### Mapa del M15

- [ ] Último CHoCH y BOS en velas cerradas.
- [ ] Rango trazado (0 al final, 0,5 como zona).
- [ ] ¿BOS tras retroceso de 50%? Si no, estirar rango.
- [ ] POIs intactos en Premium/Discount (OB actual/previo, H1/H4, BB, MB, gap — confluencia) + H4/D1 verificado.
- [ ] EQH/EQL, PDH/PDL y gaps marcados.
- [ ] Amplitud revisada frente a volatilidad de la sesión.

### Risk Entry (a favor del M15)

- [ ] Precio en premium (ventas) o discount (compras) del M15.
- [ ] CHoCH de swing en M1 con cierre de cuerpo.
- [ ] Swings independientes (≥3 velas, color opuesto, sin compartir).
- [ ] Orden en OB intacto origen del CHoCH.
- [ ] Sin liquidez intacta pegada detrás del stop.
- [ ] POI de M15 cercano (confluencia).

### Sniper Entry (a favor del M15)

- [ ] Precio en premium (ventas) o discount (compras) del M15.
- [ ] CHoCH + BOS en M1 con swings independientes.
- [ ] Orden en OB intacto del BOS (o base de consolidación).
- [ ] Sin liquidez intacta pegada detrás del stop.
- [ ] OB del CHoCH reservado para reentrada única si salta.

### Confirmation Entry (contra el M15)

- [ ] Dentro de ventana y límite contratendencia del plan.
- [ ] En el extremo terminal de la pierna M15 (Fib 0.00–0.21, antes de 12:00 BRT).
- [ ] CHoCH + BOS en M1 contra M15, swings independientes.
- [ ] Orden en OB del CHoCH en la punta (nunca BOS OB).
- [ ] Al menos 3:1 hasta el 50% del tramo actual de M15 (objetivo fijo +3R en o antes de 50%).
- [ ] Confluencia fuerte (POI + sweep + libre detrás del stop).

### Antes de enviar la orden

- [ ] Orden limitada 2–3 ticks antes del borde del OB (o 50% MT si el OB es muy grande).
- [ ] Stop unos ticks más allá del bloque y liquidez; tamaño al presupuesto.
- [ ] Espacio libre de ≥ 3R antes de la primera barrera.
- [ ] El precio no tocó el objetivo aún (si llega antes, cancelar).
- [ ] Breakeven estandarizado en +1,33R (tick de 5 pts en WIN).
- [ ] Sin vetos de la sección 2.4 y dentro del límite diario.

### Vetos obligatorios (Sección 2.4)

- [ ] El borde lejano del OB nunca fue violado antes del CHoCH/BOS.
- [ ] Sin noticias de alto impacto en la ventana de la orden.
- [ ] Sin operar contra M15 fuera del extremo terminal (Fib 0.00–0.21).

---

## D.4 Playbook 2 · FVG / iFVG (CME NQ / MNQ · ET)

### Mapa pre-apertura

- [ ] H4 y 15m: dirección principal, DOL (IRL → ERL) y espacio.
- [ ] Aperturas (00:00, 08:30, 09:30, 13:30 ant.), NDOG y NWOGs.
- [ ] Liquidez: PDH/PDL, lunes, Asia, Londres, 08:00–09:30 (+ AM/almuerzo en PM).
- [ ] POIs de 15m y H4 en el camino marcados.
- [ ] Hipótesis del día (AMD / tendencia / rango) e invalidación.
- [ ] Niveles X y Y definidos (“solo compro arriba de X / vendo abajo de Y”).

### Gatillo y Filtros

- [ ] Del lado correcto del bloque de aperturas.
- [ ] Alineado al flujo de 15m (o solo extremos en rango).
- [ ] FPFVG bien proporcionado (o POI + sweep + iFVG en Asia/HTF).
- [ ] Reacción a sweep, POI 15m/H4 o continuación/Breaker.
- [ ] Zona limpia (sin FVGs opuestos apilados).
- [ ] Tipo 1 (iFVG/V): cuerpo cerró más allá de toda la zona + aperturas.
- [ ] Tipo 2 (Rechazo/BPR/Cont.): cierre firme fuera de zona (no vela en contra).
- [ ] Mecha contraria ≤ cuerpo (envolvente presente en Tipo 1).
- [ ] Primera vela fuerte y no sobreextendida (≤ 2× ancho del FVG).
- [ ] Sin defensa contraria (apertura, FVG/OB 15m, NWOG) antes de +1R.
- [ ] Espacio libre hasta +2R y sin noticia inminente.

### Orden y Gestión

- [ ] A mercado al cierre de la vela gatillo.
- [ ] Stop estrictamente fuera del borde lejano del FVG defendido y del extremo barrido (+ buffer, nunca dentro del FVG ni sobre una apertura).
- [ ] Tamaño calculado según stop dentro del riesgo y drawdown.
- [ ] BE planeado en +1R y salida integral en +2R.
- [ ] Dentro de ventana, semáforo (2ª travesía completa del FPFVG = bloqueo chop) y límite diario.

### Chequeo de sesgo (2 “sí” = no entres)

- [ ] ¿El último impulso se frenó antes de la liquidez?
- [ ] ¿El extremo de esta pierna quedó corto frente al previo?
- [ ] ¿Un FVG a favor acaba de invertirse en iFVG en contra?

---

## D.5 Playbook 3 · Modelo ICT 2022 (Universal)

### Narrativa HTF y Sweep

- [ ] Sesgo HTF (D1/H4/M15) claro y DOL opuesto intacto (≥ 2R).
- [ ] Dentro de Killzone activa (Londres 02:00–05:00 o NY AM 08:30–11:00 ET) y sin noticia inminente.
- [ ] Barrida relevante de liquidez opuesta (SSL/BSL en POI HTF o con SMT).
- [ ] MSS / CHoCH en LTF (M1–M5) con cierre de cuerpo y desplazamiento dejando FVG.

### Entrada, Stop y Gestión

- [ ] FVG (o superposición BB + FVG = Unicorn) en Discount (< 50%) para compra o Premium (> 50%) para venta.
- [ ] Orden límite en borde del FVG / Unicorn (o CE 50% si es ancho).
- [ ] Stop más allá del sweep (o del BB/FVG sin liquidez detrás) + BE en +1R y objetivo 2R–3R.
- [ ] Cancelar de inmediato si el precio toca el objetivo antes de llenar la orden límite.

---

## D.6 Filtro de 3 segundos antes del clic

- [ ] ¿Está en mi plan?
- [ ] ¿El contexto lo permite?
- [ ] ¿El riesgo entra en el límite?

> Resume en una línea por qué entras. Un solo "no" = manos quietas.

## D.7 Post-sesión

- [ ] Capturas antes y después guardadas (incluyendo setups saltados).
- [ ] Revisión diaria hecha: día previsto × real y veredicto de proceso.
- [ ] Cada trade registrado en E.1.
- [ ] Resumen diario registrado en E.2.
- [ ] Reto de las 20 operaciones actualizado.
- [ ] Límites de la próxima sesión revisados.

## D.8 Revisión semanal (día fijo)

- [ ] Total de trades, % dentro del plan y resultado neto en R.
- [ ] Qué ejecuté bien esta semana.
- [ ] Errores y dudas principales.
- [ ] Patrones por sesión, setup, día y emoción.
- [ ] Máximo un ajuste concreto para la próxima semana.
- [ ] Límites semanales/mensuales y pausas respetados.

## Notas de la sesión

- …
- …
- …
