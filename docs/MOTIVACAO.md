# Motivação e movimento (Saúde.ia, ciclo 89)

## O que entrou
- **Início (ciclo 124):** a semana em 7 marcas, com a meta e a pista pequena; semanas seguidas; nível, medalhas e a próxima prova perto viram atalhos. Pontos do mês e progresso do nível ficam na tela de medalhas.
- **Missão do dia:** abre a tela quando não há plano, prova na semana nem recuperação. Com o próximo treino em outro dia ou na recuperação, vira uma linha no cartão da semana. Em dia de treino do plano ou na semana da prova, não aparece.
- **Movimento:** luz que percorre a pista, volta que avança com a meta, comemoração de medalha e de meta, respostas ao toque.
- **Aparência:** 8 cores de fundo, tema automático, claro ou escuro, e movimento ligado ou reduzido.
- **Seu ano no Início (ciclo 142):** em dezembro (o ano atual) e janeiro (o ano que passou), um cartão leva à retrospectiva, com pelo menos 3 atividades no ano. "Ocultar" vale até o ano seguinte.
- **Avatar de cada pessoa (ciclo 360):** em Você › Perfil, a pessoa monta o próprio avatar e ele corre o trajeto e comemora as medalhas. As escolhas ficam em `state.av360` e entram na cópia de segurança. A foto de uma camiseta é recortada no aparelho, e só o recorte pequeno é guardado. Tudo está liberado; itens só do PRO ficam para depois.
- **Avatar na imagem e número da prova (ciclo 361):** na tela de compartilhar, o avatar aparece ao lado do trajeto, e "Tirar o avatar" fica lembrado no aparelho. Nos seis dias antes de uma prova salva e no dia dela, ele usa o número de peito com o nome da prova: na imagem, no trajeto, na medalha e nas telas paradas.
- **Mais pessoas no avatar (ciclo 500):** cadeira de rodas, cadeira de corrida (que vira handbike no pedal), bengala branca, atleta-guia com a corda que une as mãos (no pedal, a pessoa aparece sozinha por enquanto), prótese de braço, braço sem o antebraço, corpos maiores, gestante, baixa estatura, sensor de glicose e cordão de girassol. Ficam junto das outras opções, sempre grátis, e não mudam a velocidade no trajeto. Conjuntos e Sortear nunca mexem no corpo nem no apoio.
- **Avatar a partir de uma foto (ciclo 540):** a pessoa enquadra o rosto em um molde e o app lê, no aparelho, a cor da pele, a cor do cabelo, barba e óculos, e preenche o avatar; ela escolhe o corte e ajusta o resto. É leitura de cor e contraste em pontos fixos do molde (`leRosto` e `sugere`), sem reconhecer a pessoa. A foto fica só na memória e some ao confirmar. Corpo, idade, gênero e deficiência não são deduzidos. Medido em 110 rostos gerados por computador (SFHQ, licença MIT, fora do repositório): o tom de pele é estável com pequenos erros de enquadramento; a cor do cabelo falha quando o fundo é parecido; o corte não dá para ler bem, por isso é sempre escolha da pessoa.
- **Rosto parecido com o da foto (ciclo 640):** ao confirmar a foto, o app também lê o formato do rosto, os olhos, as sobrancelhas, o nariz e a boca, e o avatar é desenhado com eles, no estilo de sempre. Pele, cabelo, cor dos olhos, barba, óculos, marcas e chapéus continuam sendo escolhas.
  - Leitor: MediaPipe Face Landmarker, em `web/rosto` (licença Apache 2.0, com `LICENCA.txt` e `TERCEIROS.txt`). Vem dentro do app, abre só ao confirmar uma foto e fecha em seguida. **Usar a versão 0.10.21:** as mais novas (conferido na 1.5.0) mandam dados de uso ao Google.
  - Origem: `@mediapipe/tasks-vision` 0.10.21 do npm (`vision_bundle.mjs` virou `leitor.js`, sem a linha do mapa; `vision_wasm_internal` virou `motor`) e `face_landmarker.task`, float16, versão 1.
  - Guardado: 117 pontos arredondados, no tamanho do avatar, em `state.av360.cara`. Não vai para a Turma (`avatarTM`). A foto some.
  - Rosto de lado, sem rosto ou aparelho sem suporte: fica a leitura de cores do ciclo 540.
  - A CSP do RUN by MR ganhou `'wasm-unsafe-eval'`, que libera só WebAssembly, não `eval`.
- **Avatar em movimento (ciclo 350):** no detalhe de corrida, caminhada, trilha e pedal com trajeto, um botão mostra o avatar percorrendo o mapa em 6 a 12 segundos, no ritmo gravado, sem contar pausas. Ele também se mexe no cartão de medalha. É desenhado na hora, no aparelho, sem vídeo, imagem ou internet. Com movimento reduzido, o botão não aparece e a medalha fica parada.
- **Vídeo do avatar no trajeto (ciclo 690):** em Compartilhar, "Criar vídeo do meu avatar" gera um MP4 de 12 segundos, em pé (1080 × 1920) e sem som, para o Stories e o Reels. O avatar corre o trajeto no ritmo gravado, com o número de peito que a pessoa digitar, e comemora no fim. Quem não montou o avatar vê a silhueta; quem escolheu não usar avatar não vê o botão.
  - É desenhado e codificado no aparelho (WebCodecs, H.264). Nada é enviado, e o app não guarda o vídeo nem o número. Se o aparelho não consegue em 1080 × 1920, tenta em 720 × 1280; se não consegue, avisa.
  - Privacidade: sai só a linha, sem mapa e sem o começo e o fim (`semCasa`). Cidade, data e horário não aparecem, nem no nome do arquivo. O nome da prova começa desligado, porque conta o lugar e o dia. Dá para trocar o trajeto por uma pista, e isso é automático no trajeto curto e na esteira.
  - No Android, `saveVideo` salva em Filmes/MR e abre a escolha do app. Android 9 ou anterior escolhe onde salvar.
- **Proporção de atleta (ciclo 620):** o avatar e a silhueta têm cabeça menor, pernas mais longas, olhos menores e bochechas sem rosado, para não parecerem infantis. Em pé, o corpo mede cerca de quatro cabeças (antes, duas e meia). As escolhas de cada pessoa não mudam, e nada precisa ser montado de novo. A cabeça é reduzida por `CAB6` e as pernas alongadas por `alt`; `AV360.rosto(avatar)` dá o recorte do rosto para fotos de perfil. Sentado ou no pedal, as pernas ficam como eram, para alcançar a cadeira e a bicicleta.
- **Silhueta no lugar do Zippi (ciclo 610):** o mascote Zippi saiu. Quem não montou o avatar vê uma silhueta lilás; no Início, ela tem um sinal de mais e abre a criação do avatar. Quem não quer avatar toca em "Não usar avatar" em Você › Perfil: somem o avatar, a silhueta e o convite, um ponto percorre o trajeto e a medalha mostra o ícone. A escolha fica no aparelho (`atlas.av360sem`), o avatar montado continua guardado. Na Turma, ele também some para os outros, que passam a ver a inicial do apelido (`avatar610`, em `web/saude.html`); volta quando a pessoa volta a usar.

- **Volta ao app (ciclo 370):** só para quem aceita, e tudo se desliga em ☰ › Lembretes.
  - Depois de concluir uma gravação, um convite único para o lembrete, com dias e horário sugeridos. Quem já usa lembretes recebe só a oferta do resumo e do convite para voltar.
  - Na segunda-feira, o resumo da semana que passou vai junto do aviso do dia. Não sai em véspera ou dia de prova, nem depois de semana vazia. No Início, o cartão fica de segunda a quarta, ou até "Entendi".
  - Com 10 e com 21 dias sem abrir o app, um convite leve para voltar. Depois, silêncio até a pessoa abrir de novo.
  - Quem liga o lembrete pelo plano em 4 perguntas continua recebendo só os treinos do plano.

- **Frase do dia (ciclo 510):** uma linha no alto do Início, sem notificação e sem internet. Nada sai do aparelho.
  - Primeiro vem a frase que combina com o dia da pessoa: prova hoje, chegada nos últimos três dias, véspera, contagem (30, 14, 7 e 3 dias), primeira atividade, treino já feito, volta depois de 14 dias, descanso marcado, treino do plano, três dias seguidos, dia seguinte a um treino longo.
  - A frase geral só aparece quando não há nada próprio a dizer. Todas passam uma vez antes de repetir. As de corrida só aparecem para quem corre.
  - No quadro de uma data especial, a frase da data fica no lugar.
  - Ao escrever novas: frase nossa, sem autor citado, sem peso, culpa, comparação ou "aguente a dor", e que sirva também para quem usa cadeira de rodas. Até 90 letras.

- **Álbum de figurinhas (ciclo 530):** cada prova salva e concluída vira uma figurinha com o avatar (ou a silhueta), a cidade, a data e a distância. Abre no Início, na linha "Álbum de provas", e em Provas › Suas provas.
  - Concluída é a mesma conta da medalha: corrida registrada no dia, na distância da prova. A prova que a pessoa não correu não aparece.
  - As provas salvas que ainda vêm ganham um espaço vazio.
  - A imagem para compartilhar tem 1080 × 1920 e é desenhada no aparelho. Só se guarda em `state.alb530` quais figurinhas já foram abertas.
  - Sem sorteio, compra nem figurinha rara: 3 km e maratona valem o mesmo.
  - Cidade com desenho próprio: ver `CID` no ciclo 530. As outras usam uma silhueta genérica.

## Referências e escolhas
| Referência | O que mostra | Como usamos |
|---|---|---|
| Mazeas et al., JMIR 2022 (16 estudos, 2.407 pessoas) | efeito pequeno a médio sobre a atividade física, menor depois que a intervenção termina | medalhas, níveis e missões ligados a mexer o corpo |
| INSEAD Knowledge, sequências de consumo | destacar uma sequência quebrada reduz a vontade de continuar | a tela nunca diz que a sequência foi perdida |
| Duolingo (UX Magazine) | sequência mais fácil de manter aumentou a permanência | a sequência é por semana, não por dia |
| Strava, Nike Run Club | desafios, recordes e conquistas | já existentes, agora reunidos no medalheiro |

## Limites que adotamos
- O objetivo é a pessoa voltar com frequência e se mexer, não ficar horas olhando a tela.
- Depois de três dias seguidos de treino, a missão sugere descanso.
- Distância e velocidade não dão pontos, para não incentivar exagero.
- Sem mensagem de culpa, sem contagem regressiva falsa e sem notificação que a pessoa não aceitou.

## Pontos (mesma regra prevista para o ranking PRO)
10 por dia ativo, 5 por atividade (até 2 por dia), 20 por semana com 3 dias ativos, 15 por prova salva concluída. Atividade digitada à mão vale cerca de metade.
