# Minha prova (ciclo 681)

Uma tela com tudo da prova salva: tempo e ritmo previstos, subidas, plano de treino, inscrição, kit e clima.

- **Onde abre:** cartão no alto da aba Provas, botão "Minha prova" na prova salva e no cartão da semana da prova, no Início.
- **Qual prova:** a do plano de treino; sem plano, a próxima salva. Com mais de uma, a pessoa troca na própria tela.
- **Tempo e ritmo:** a mesma conta da estratégia (corridas dos últimos 120 dias), com as subidas quando o percurso tem altitude confiável. Sem corrida recente, a tela pede uma de 3 km ou mais.
- **Sem percurso (a maioria das provas):** a tela diz que ainda não foi encontrado e mostra o terreno do centro da cidade, avisando que o da prova pode ser diferente. Não inventa subida.
- **Kit:** a frase do organizador, quando o calendário tem, e um campo para a pessoa anotar.

## Treino de subida
- **Quando o percurso pede:** subida de 20 m ou mais, ou 5 m ou mais de subida por km, na distância escolhida.
- **Plano novo:** já nasce com subidas, e a tela avisa quantas. **Plano que já existe:** só muda se a pessoa tocar em "Pôr subidas no plano". Dá para tirar.
- **Cidade com morros, sem percurso:** as subidas são oferecidas, nunca postas sozinhas.
- **O que muda:** só tiros do meio do plano. A primeira semana e as duas últimas ficam iguais, assim como os dias e o que já foi feito. Na maratona, uma troca sim e outra não.
- **Séries:** 6 × 45 s, 8 × 45 s, 6 × 60 s e 8 × 60 s, com volta leve. A voz não cobra ritmo na subida.
- **Quem alterna corrida e caminhada:** o plano não muda; a tela sugere um treino leve em rua com subida.

## Dados
Só no aparelho e no backup. Em `state.dia94[id]`: `ins` (inscrito), `pk` (kit retirado), `kt` (onde retirar) e `km` (distância). No plano: `race.sub`.
