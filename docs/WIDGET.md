# Widget do Saúde.ia na tela inicial (ciclo 123)

Mostra o tempo de atividade da semana, de segunda a domingo como no Início, a quantidade ou o próximo treino do plano e o botão **Gravar**, que abre a escolha da atividade sem começar sozinho. A pessoa coloca em Você › Perfil › Widget na tela inicial, ou segurando a tela inicial do celular.

## O que fica à vista
O widget aparece para quem pega o celular. A página manda ao Android só isto: por dia, segundos, minutos e quantidade; do plano, o nome e a data do próximo treino. Peso, batimentos, objetivo, distância, trajeto e nomes de atividades não saem da base do app.

- Sem widget na tela inicial, nada é calculado nem guardado.
- O resumo fica fora da base cifrada, na área privada do app. É apagado ao retirar o último widget e ao apagar os dados.
- Com digital ou PIN para abrir o app, o resumo é apagado e o widget mostra só o botão.

## Avatar (ciclo 531)
Opção "Mostrar o avatar", desligada até a pessoa marcar em Você › Perfil › Widget na tela inicial. Entra à esquerda quando o widget tem pelo menos 280 × 110 dp.

- A página desenha quatro poses em PNG (400 × 560) e só manda de novo quando o avatar muda. Ficam na área privada do app (`files/widget_*.png`) e são apagadas com o resumo, ao desligar a opção ou com digital/PIN.
- Quem escolhe a pose é o `WeekWidget`, na hora de desenhar, para mudar à meia-noite sem abrir o app: atividade hoje, comemora; prova salva em até 6 dias, número de peito; descanso marcado ou próximo treino do plano em outro dia, descansa; no resto, pronto para treinar.
- Vão também a data da próxima prova salva, sem o nome, e se hoje foi marcado como descanso. A linha passa a dizer "Sua prova: faltam 3 dias".
- O avatar nunca aparece triste nem cobra treino.

## Bateria
`updatePeriodMillis` é 0. O widget muda quando o app salva algo e na virada do dia, por um alarme que não acorda o celular (`AlarmManager.RTC`).

## Arquivos
`WeekWidget.java` (desenho e textos), `WidgetBridge.java` (ponte `AtlasWidget`), `res/layout/widget_*.xml`, `res/values*/widget.xml` (cores) e o ciclo 123 de `web/saude.html`. Os recursos ficam em `main`, mas o widget só é declarado no manifesto do Saúde.ia.

Testes: bloco `widget` em `tests/test_regressoes.py`; `widget_place` e `widget_after_run` em `tests/emulator_smoke.py`.
