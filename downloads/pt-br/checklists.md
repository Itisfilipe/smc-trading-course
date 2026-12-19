# Checklists Operacionais

Manual SMC / ICT  ·  Português  ·  D.1–D.8

Para estudo, replay e pregão ao vivo. Escolha D.3 (Playbook 1 · Order Block), D.4 (Playbook 2 · FVG / iFVG) ou D.5 (Playbook 3 · Modelo ICT 2022) conforme o seu modelo operacional.

- **Data:** …
- **Mercado e sessão:** …
- **Fuso horário:** …

## D.1 Pré-mercado (5–10 min)

- [ ] Checklist de prontidão feito (sem vetos).
- [ ] Plano de trade e limites de risco lidos.
- [ ] Calendário, notícias e feriados conferidos no fuso do ativo.
- [ ] Mapa do gráfico pronto (Preparação B).
- [ ] Cenários escritos: principal, alternativo e ficar de fora.
- [ ] Trava automática da plataforma ativada.
- [ ] Decidi conscientemente que hoje é dia de operar.

## D.2 Nota de contexto (opcional)

### HTF (H4 / M15)

- [ ] Liquidez relevante marcada (M, W, D, H4, M15).
- [ ] Ciclo IRL ↔ ERL claro.
- [ ] Última quebra do HTF a favor.
- [ ] POI de HTF (OB, FVG ou Breaker).
- [ ] OTE no H4 / M15 (confluência).

### LTF (M5 / M1)

- [ ] Liquidez da sessão identificada.
- [ ] Liquidez local / sweep claro.
- [ ] IRL e ERL no M5.
- [ ] CHoCH ou BOS confirmado no LTF.
- [ ] Zona limpa de reação (OB, FVG ou Breaker).
- [ ] OTE no LTF.
- [ ] Setup completo do meu playbook.

---

## D.3 Playbook 1 · Order Block (B3 IND / WIN · BRT)

### Mapa do M15

- [ ] Último CHoCH e último BOS marcados em velas fechadas.
- [ ] Range traçado (0 no fim, 0,5 como região).
- [ ] BOS veio de retração de 50%? Se não, range esticado.
- [ ] POIs intactos no Premium/Discount (OB atual/anterior, H1/H4, BB, MB, gap — confluência) + H4/D1 conferido.
- [ ] EQH/EQL, PDH/PDL e gaps marcados.
- [ ] Amplitude conferida com a volatilidade da sessão.

### Risk Entry (a favor do M15)

- [ ] Preço em premium (venda) ou discount (compra) do M15.
- [ ] CHoCH de swing no M1 com fechamento de corpo.
- [ ] Swings independentes (≥3 velas, cor oposta, sem compartilhar vela).
- [ ] Ordem no OB intacto que originou o CHoCH.
- [ ] Sem liquidez intacta colada atrás do stop.
- [ ] POI de M15 próximo (reforço).

### Sniper Entry (a favor do M15)

- [ ] Preço em premium (venda) ou discount (compra) do M15.
- [ ] CHoCH + BOS no M1 com swings independentes.
- [ ] Ordem no OB intacto do BOS (ou base de consolidação).
- [ ] Sem liquidez intacta colada atrás do stop.
- [ ] OB do CHoCH reservado para reentrada única se stopar.

### Confirmation Entry (contra o M15)

- [ ] Dentro da janela e limite de contratendência do plano.
- [ ] No extremo terminal da perna M15 (Fib 0.00–0.21, antes das 12:00 BRT).
- [ ] CHoCH + BOS no M1 contra o M15, swings independentes.
- [ ] Ordem no OB do CHoCH na ponta (nunca no OB do BOS).
- [ ] Espaço de pelo menos 3:1 até 50% da perna atual do M15 (alvo fixo +3R no teto de 50% ou antes).
- [ ] Confluência forte (POI + sweep + sem liquidez atrás do stop).

### Antes de enviar a ordem

- [ ] Ordem limitada 2–3 ticks antes da borda do OB (ou 50% MT se o OB for grande demais).
- [ ] Stop alguns ticks além do bloco e liquidez; mão calculada no orçamento.
- [ ] Espaço livre de ≥ 3R até a primeira barreira.
- [ ] Preço ainda não bateu no alvo (se bater antes, cancelar).
- [ ] Breakeven padronizado em +1,33R (tick de 5 pts no WIN).
- [ ] Sem vetos da seção 2.4 e dentro do limite de trades.

### Vetos obrigatórios (Seção 2.4)

- [ ] OB nunca teve a borda distante violada antes do CHoCH/BOS.
- [ ] Sem notícias de alto impacto na janela da ordem.
- [ ] Sem operar contra o M15 fora do extremo terminal (Fib 0.00–0.21).

---

## D.4 Playbook 2 · FVG / iFVG (CME NQ / MNQ · ET)

### Mapa pré-abertura

- [ ] H4 e 15m: direção principal, DOL (IRL → ERL) e espaço.
- [ ] Aberturas (00:00, 08:30, 09:30, 13:30 ant.), NDOG e NWOGs.
- [ ] Liquidez: PDH/PDL, segunda, Ásia, Londres, 08:00–09:30 (e manhã/almoço à tarde).
- [ ] POIs de 15m e H4 no caminho marcados.
- [ ] Hipótese do dia (AMD / tendência / range) e invalidação.
- [ ] Níveis X e Y definidos (“só compro acima de X / vendo abaixo de Y”).

### Gatilho e Filtros

- [ ] Do lado certo do bloco de aberturas.
- [ ] Alinhado com o fluxo do 15m (ou nas pontas se lateral).
- [ ] FPFVG bem proporcionado (ou POI + sweep + iFVG na Ásia/HTF).
- [ ] Reação a sweep, POI de 15m/H4 ou continuação/Breaker.
- [ ] Zona limpa (sem FVGs opostos empilhados).
- [ ] Tipo 1 (iFVG/V): corpo fechou além de toda a zona + aberturas.
- [ ] Tipo 2 (Rejeição/BPR/Cont.): vela fechou forte fora da zona (não na vela contra).
- [ ] Pavio contrário ≤ corpo (engolfo presente no Tipo 1).
- [ ] Primeira vela forte e não esticada (≤ 2× largura do FVG).
- [ ] Nenhuma defesa contrária (abertura, FVG/OB 15m, NWOG) antes de +1R.
- [ ] Espaço livre até +2R e sem notícia imediata.

### Ordem e Gestão

- [ ] A mercado no fechamento da vela gatilho.
- [ ] Stop estritamente fora da borda distante do FVG defendido e do extremo varrido (+ buffer, nunca dentro do FVG ou em abertura).
- [ ] Mão calculada pelo stop dentro do limite e drawdown.
- [ ] BE programado em +1R e saída integral em +2R.
- [ ] Dentro da janela, semáforo (2ª travessia completa do FPFVG = trava de chop) e limite de trades do dia.

### Checagem de viés (2 “sim” = não entre)

- [ ] Último impulso travou antes da liquidez?
- [ ] Extremo desta perna ficou aquém do anterior?
- [ ] FVG a favor acabou de virar iFVG contra?

---

## D.5 Playbook 3 · Modelo ICT 2022 (Universal)

### Narrativa HTF & Sweep

- [ ] Viés HTF (D1/H4/M15) claro e DOL oposto intacto (≥ 2R).
- [ ] Dentro de Killzone (Londres 02:00–05:00 ou NY AM 08:30–11:00 ET) e sem notícia imediata.
- [ ] Sweep relevante de liquidez oposta (SSL/BSL em POI HTF ou com SMT).
- [ ] MSS / CHoCH no LTF (M1–M5) com corpo fechado e deslocamento deixando FVG.

### Entrada, Stop e Gestão

- [ ] FVG (ou sobreposição BB + FVG = Unicorn) no Discount (< 50%) p/ compra ou Premium (> 50%) p/ venda.
- [ ] Ordem limite na borda do FVG / Unicorn (ou CE 50% se amplo).
- [ ] Stop além do sweep (ou além do BB/FVG sem liquidez atrás) + BE em +1R e alvo 2R–3R.
- [ ] Cancelar imediatamente se o preço atingir o alvo antes de preencher a ordem.

---

## D.6 Trava de 3 segundos antes do clique

- [ ] Está no meu plano?
- [ ] O contexto permite?
- [ ] O risco está dentro do limite?

> Resuma em uma frase por que está entrando. Um único "não" = não clica.

## D.7 Pós-pregão

- [ ] Prints pré-entrada e pós-pregão salvos (incluindo sinais pulados).
- [ ] Revisão feita: dia previsto × real e veredito de processo.
- [ ] Cada trade lançado em E.1.
- [ ] Resumo do dia lançado em E.2.
- [ ] Desafio das 20 operações atualizado.
- [ ] Limites da próxima sessão conferidos.

## D.8 Revisão semanal (dia fixo)

- [ ] Total de trades, % dentro do plano e resultado líquido em R.
- [ ] O que executei bem esta semana.
- [ ] Principais erros e hesitações.
- [ ] Padrões por sessão, setup, dia da semana e emoção.
- [ ] No máximo um ajuste concreto para a próxima semana.
- [ ] Limites semanais/mensais e pausas respeitados.

## Notas da sessão

- …
- …
- …
