# Checklists

SMC / ICT   ·   PT-BR   ·   D.1-D.7

Para estudo e simulação. Adapte horários e limites ao seu mercado. Escolha D.3 ou D.4 conforme o método. Em cada seção, use apenas o bloco do cenário em estudo.

- **Data**  …
- **Mercado e sessão**  …
- **Fuso horário**  …

## D.1 Pré-mercado (5 a 10 minutos)

- [ ] Checklist de prontidão feito.
- [ ] Plano de trade lido, com o GR e as metas.
- [ ] Conferi o fuso, os pregões disponíveis, feriados e notícias do ativo. Omiti janelas sem negociação.
- [ ] Mapa do método pronto. Revisei o roteiro da sessão.
- [ ] Cenários escritos: principal, alternativo e não fazer nada.
- [ ] Trava da plataforma ligada.
- [ ] Decidi se hoje é dia de operar.

## D.2 Ficha opcional de contexto

Opcional, e a testar. Não substitui o checklist do método: nenhum item desta ficha é obrigatório para uma entrada válida. Ela serve para dar uma nota de contexto ao trade e ver no diário se essa nota importa.

### Contexto no HTF (H4, M15)

- [ ] Liquidez do mês, da semana, do dia, do H4 e do M15.
- [ ] IRL e ERL: o preço vem de um e vai para o outro?
- [ ] Última quebra do HTF a favor.
- [ ] POI de HTF: OB, FVG ou breaker.
- [ ] OTE no H4 e no M15 (fator secundário).

### Contexto no LTF (M5, M1)

- [ ] Liquidez da sessão.
- [ ] Liquidez do LTF.
- [ ] IRL e ERL no M5.
- [ ] CHoCH ou BOS no LTF.
- [ ] Zona de reação: OB, FVG ou breaker.
- [ ] OTE no LTF.
- [ ] O setup do seu método.

Nota de contexto pelos itens de HTF marcados. Alta com 4 ou 5, média com 3, baixa com até 2. Teste no diário se a nota faz diferença. Ela não mede a chance de acerto nem define o tamanho da posição.

---

- **Data**  …
- **Mercado e sessão**  …

## D.3 Método OB

No capítulo 3, o OB é a última vela oposta ao impulso que rompe um swing por fechamento. Defina o risco em função da estrutura e da volatilidade.

### Mapa do M15

- [ ] Último CHoCH e último BOS do M15.
- [ ] Range da perna do BOS (ou do CHoCH se ainda sem BOS), com 0 no fim e 0,5 como região.
- [ ] O BOS veio de retração até o Equilibrium (~50%)? Senão, é continuação de fluxo (estica o range).
- [ ] POI: OB do M15 dentro do range, com reação acompanhada no M5, não consumido (confluência, não obrigação).
- [ ] Liquidez e gap do M15 marcados: topos e fundos iguais, máximas/mínimas do dia e da semana e gap de abertura.
- [ ] Comparei a amplitude com a volatilidade da sessão e conferi a estrutura no H1, M15 e M5.

### Risk Entry, a favor do M15

- [ ] Preço no premium (venda) ou discount (compra) do M15, com o 0,5 lido como região.
- [ ] CHoCH de swing no M1, com fechamento: quebrou o swing que originou o último extremo.
- [ ] Swings independentes: três velas ou mais, uma de cor oposta, sem vela compartilhada.
- [ ] Ordem no OB intacto que originou o CHoCH (não violado antes da quebra).
- [ ] Nenhuma liquidez intacta logo além do OB, perto do stop.
- [ ] POI do M15 por perto? Reforça; não é obrigatório.

### Sniper Entry, a favor do M15

- [ ] Preço no premium (venda) ou discount (compra) do M15, com o 0,5 lido como região.
- [ ] CHoCH e depois BOS no M1, na mesma direção, com swings independentes.
- [ ] Ordem no OB intacto do BOS (ou base, inside bar ou imbalance no caminho).
- [ ] Nenhuma liquidez intacta logo além do OB, perto do stop.
- [ ] OB do CHoCH reservado para a reentrada, se a Sniper stopar.

## Notas

- …
- …

---

- **Data**  …
- **Mercado e sessão**  …

## D.3 Método OB

### Confirmation Entry, contra o M15

- [ ] Janela e limite de perdas para contratendência definidos no plano.
- [ ] Ordem na extremidade do lado oposto do range do M15 (~0,79 da perna menor).
- [ ] CHoCH e depois BOS no M1 contra o M15, com swings independentes.
- [ ] Ordem no OB intacto do CHoCH, na extremidade da perna; nunca no OB do BOS.
- [ ] O 0,5 do range do M15 dá pelo menos 3:1 até a entrada.
- [ ] Mais confluência que nas entradas a favor (POI, liquidez varrida, sem liquidez além do stop).

### A ordem, antes de enviar

- [ ] Entrada limite na borda próxima (inferior na venda, superior na compra). Uma entrada mais profunda pode ficar sem execução.
- [ ] Stop estrutural além do bloco e da liquidez próxima. Tamanho ajustado ao risco em dinheiro.
- [ ] Espaço para pelo menos 3R antes da primeira barreira. Na Confirmation, alvo no meio do range do M15.
- [ ] O preço ainda não chegou ao alvo. Se chegar antes da execução, a ordem será cancelada.
- [ ] Regra de breakeven definida em R antes da ordem.
- [ ] Dentro do horário, sem veto da seção 3.3.1 e dentro do limite de trades do dia.

### Antecipações (opcional - Flip / Breaker / Imbalance / Candle M5)

- [ ] Sempre a favor do M15 e na região certa (premium/discount) - nunca fora de região.
- [ ] Flip validado (rompeu estrutura) / Breaker em swap zone (ideal 50%-61% ou gap) / Candle a candle apenas no M5.
- [ ] Stop além do extremo da estrutura. Se o risco não couber, aguarde ou descarte.

## Notas

- …
- …

---

- **Data**  …
- **Mercado e sessão**  …

## D.4 Método FVG/iFVG · NQ / MNQ

Exemplo histórico · NQ / MNQ · ET

### Mapa, antes das 09:30

- [ ] H4 e 15m: direção principal, DOL diário (PDH/PDL, IRL → ERL) e espaço até o alvo.
- [ ] NQ · Aberturas disponíveis (00:00, 08:30, 09:30 e 13:30 anterior, ET). NDOG às 18:00 e NWOG das cinco semanas anteriores, se houver.
- [ ] NQ · PDH/PDL do último pregão, segunda, Ásia, Londres e 08:00-09:30 ET somente com negociação. À tarde, inclua a manhã e o almoço.
- [ ] FVG, OB, breaker (e PB secundário) de 15m e H4 no caminho.
- [ ] Hipótese do dia registrada (AMD, tendência, faixa ou consolidação). Defini o que a invalida.
- [ ] "Só compro acima de X / só vendo abaixo de Y".

### O gatilho

- [ ] O preço está do lado certo do bloco de aberturas (abertura perto no caminho precisa ser vencida pela vela).
- [ ] A favor do fluxo do 15m/HTF (evitar contra a tendência principal; em 15m lateral, operar só nas pontas).
- [ ] Se NY AM/PM: FPFVG marcado (regra fixa do plano p/ vela das 09:30) e de bom tamanho. (Na Ásia ou correção de HTF: POI + sweep + iFVG / iFVG da perna do sweep.)
- [ ] Reação a um sweep ou a um POI de 15m/H4 (fechado no timeframe do POI), ou continuação/breaker. Se houve sweep, ele é desta reação.
- [ ] Região marcada (FPFVG, FVG 1m-5m, iFVG 15m, BPR, NWOG ou Breaker), FVG singular (sem sequência de FVGs contra) e estrutura marcada se for correção de HTF/Ásia (no FPFVG de abertura não exige estrutura prévia).
- [ ] Se Tipo 1 (iFVG / iFVG 15m / iFVG da perna / NWOG / Reversão em V): corpo fechou além da região escolhida inteira no TF marcado (FVG inteiro ou NWOG/bloco de aberturas) e das aberturas no caminho; em correção de HTF/Ásia, exige CHoCH/MSS/CISD ou iFVG da perna do sweep.

## Notas

- …
- …

---

- **Data**  …
- **Mercado e sessão**  …

## D.4 Método FVG/iFVG · NQ / MNQ

### O gatilho

- [ ] Se Tipo 2 (rejeição FPFVG / FVG continuação / BPR / Breaker / reteste NWOG ou iFVG 15m): a vela de entrada fecha forte fora da região (no BPR, fora da sobreposição já confirmada; na continuação, pós-IRL preservado com BOS). Vela de toque que fechou contra não serve.
- [ ] Pavio contrário ≤ corpo. Tipo 1 cobre a abertura anterior. O filtro estrito exige engolfar a vela inteira do FVG. No Tipo 2, o engolfo é opcional.
- [ ] É a primeira vela forte; se fechou > 2x a faixa além dela, reavaliar se espera reteste ou pula.
- [ ] Nenhuma defesa contrária antes de +1R (abertura não vencida, FVG/iFVG/OB/breaker 15m recentes, POI H4 ou NWOG aberto).
- [ ] Espaço até 2R e calendário verificado.

### O viés está em dúvida? Dois "sim" e não entre a favor dele.

- [ ] O último impulso a favor parou antes da liquidez?
- [ ] O topo (ou fundo) desta perna ficou aquém do anterior?
- [ ] Um FVG a favor acabou de virar iFVG contra?

### A ordem

- [ ] A mercado, no fechamento da vela de gatilho.
- [ ] Stop atrás da defesa (prioridade: extremo → pavio do FVG / vela de entrada → abertura do corpo em vela gigante). Nunca em cima de uma abertura.
- [ ] Calculei a posição pelo stop e pelo meu limite de perda por operação. Conferi a margem de perda restante. Se não couber o lote mínimo, fico de fora.
- [ ] Exija espaço até 2R. Ao atingir +1R, mova o stop para a entrada. Saída integral em +2R. Registre custos e slippage.
- [ ] Conferi horário, eventos e limites de perdas e operações do plano. O semáforo classifica o contexto. Nenhuma cor prevê o resultado.

## Notas

- …
- …

---

- **Data**  …
- **Mercado e sessão**  …

## D.5 Antes do clique

- [ ] Está no plano?
- [ ] O contexto permite?
- [ ] O risco está dentro dos limites?

Escreva uma linha: o que vejo e por que vou entrar. Um "não" e não clica.

- …
- …

## D.6 Depois do pregão (incluindo Revisão do Dia)

- [ ] Print ANTES da entrada e print pós-pregão com todas as entradas (pegas e puladas por hesitação).
- [ ] Roteiro de Revisão do Dia feito: tipo de dia previsto × real, minuto exato de troca de viés e veredito de processo (seção 1.3).
- [ ] Cada trade lançado no diário (E.1) com erro, emoção e se seguiu o plano.
- [ ] Linha do dia lançada em E.2 (trades, resultado, tipo de dia, emoção, atitude e hesitações).
- [ ] Bolinhas do desafio das 20 operações atualizadas.
- [ ] Revisei os limites da próxima sessão e a regra de pausa após perdas prevista no plano.

## D.7 Revisão semanal (dia fixo)

- [ ] Quantos trades, quantos dentro do plano, resultado em R.
- [ ] O que acertei.
- [ ] Onde errei e onde hesitei (sinal válido que não peguei).
- [ ] Resultado por sessão, setup, dia da semana e emoção: algum padrão?
- [ ] Um ajuste para a próxima semana, no máximo.
- [ ] Algum limite semanal ou mensal foi batido? Respeitei a pausa?

## Notas

- …
- …
