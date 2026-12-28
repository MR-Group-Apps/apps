# Primeiros minutos no Saúde.ia (ciclo 115)

Caminho de quem instala o app e quer gravar uma corrida, contado no navegador com 384 × 800:

| | Antes | Agora |
|---|---|---|
| Toques até gravar, escolhendo a modalidade | 9 | 8 |
| Telas entre os termos e a gravação | 4 | 3 |
| Toques de um aluno que chega por um link até começar o treino | 7 | 6 |

Quatro desses toques são o aceite (três confirmações e o botão) e não mudam. O pedido de localização do Android vem depois do último toque. Quem toca direto em Gravar, sem escolher a modalidade, chega em 6 (antes, 7).

- A tela "Como começar" não abre mais sozinha no Saúde.ia (`"welcome": false` em `mr.config.json`). As dicas continuam no menu ☰.
- Na primeira vez, nível, objetivo, meta e arquivar ficam recolhidos. O nível começa em iniciante, a escolha mais cautelosa: esconde gráficos de carga e não libera o plano de maratona. Antes começava em amador.
- Se a pessoa já salvou um treino recebido ou já gravou algo, a modalidade vem marcada.
- "Por onde começar" aparece no Início até a primeira atividade, ou até a pessoa ocultar, no lugar da pista zerada.
- Permissões: nenhuma é pedida ao abrir. A localização é pedida ao gravar (ou em "Usar minha localização"), o Bluetooth ao conectar a cinta ou a balança, e as notificações ao salvar um lembrete ou marcar a hora de voltar. Se a localização for negada, a tela de gravação mostra "Permitir localização". O tempo gasto na pergunta não entra na atividade.

## Tour da primeira vez (ciclo 170)

- Sete telas, depois dos termos: o ano do calendário, a ficha de uma prova, o percurso, da inscrição à chegada, gravação com voz, planos de treino e o que o app não cobra nem pede. As quatro primeiras são do calendário de provas.
- Abre uma vez para cada pessoa, inclusive para quem já usava o app, e fica no menu ☰ em "Conhecer o app". "Pular" está em todas as telas, menos na última: custa um toque a mais até gravar na primeira vez.
- O exemplo é uma prova real a até 150 km da cidade que a pessoa já escolheu no app. Sem cidade escolhida, vale Santa Maria (RS), a pedido; sem prova por perto, a mais completa do Brasil. A localização não é pedida.
- A prova e o percurso mostrados vêm da cópia do calendário que já está no app. Nada é baixado. Prova sem dado não vira promessa: a tela diz que percurso, valor e tempo aparecem só onde já existe a informação.
- Os textos não dizem "único" nem "pioneiro", porque a pesquisa de concorrentes de 23/12/2026 não sustenta isso.
- Não abre durante uma gravação nem quando o app foi aberto por link ou atalho.
- Função nova que mereça destaque: acrescentar em `T`, dentro do bloco do ciclo 170, só depois de ela estar no app.
- **Convite do avatar (ciclo 540):** quando o tour da primeira vez termina ou é pulado, o app pergunta uma vez "Quer criar o seu avatar?", com foto, escolhendo tudo, ou "Agora não". Quem sai do tour por "Ver as provas" é convidado na próxima abertura. Quem já tem avatar não é perguntado. Fica em `localStorage['atlas.av540']` (`p` é pendente, `1` é já perguntado).

## Abertura em vídeo (ciclo 490)

- Pedido (26/12/2026): largada mais realista, em rua larga, com bem mais corredores e pódio de cinco com medalhas e troféus. Na versão anterior, parte dos bonecos esperava depois da linha.
- São cinco cenas em 10 segundos (ciclo 491, pedidos de 27/12/2026): todos na largada, a torcida no meio da prova, um mosaico com os outros esportes do app (futebol, vôlei, tênis em cadeira de rodas, pedal com handbike, natação, trilha, lutas e musculação), a chegada com o objetivo de cada um e um mosaico com cinco pódios de cinco colocações (Geral, 60+, Kids, Cadeirantes e Deficiência visual). Um toque pula.
- Quem aparece: atleta em cadeira de corrida; atleta com deficiência visual, de óculos escuros, ligada pela cordinha ao guia, com "GUIA" no peito; pessoas mais velhas, de corpos diferentes e crianças. As crianças estão só no vídeo; o app para crianças é assunto futuro.
- A ideia: cada pessoa tem o próprio objetivo, e cruzar a linha é uma conquista, qualquer que seja o tempo. Por isso os cartazes, os balões da chegada e as frases do final: "Feito para você." e "Cada um com a sua chegada." (no Ano Novo, a saudação ocupa o lugar da segunda).
- O vídeo inteiro toca na primeira vez e a cada versão nova do app. Nas outras, uma versão curta, com menos de 4 s: 1 s da corrida e o cartão de uma funcionalidade, com a tela real do app. A versão já vista fica em `atlas.abertura.vista`.
- **Funcionalidades em rodízio (ciclo 493):** planos, força em 3D, voz nas curvas, calendário de provas, tiros por voz, cadeira de rodas e handbike, previsão de tempo, fichas, mapa de calor e retrospectiva. A da vez fica em `atlas.abertura.vez`. Textos e ordem: lista `F` do bloco `abertura95`.
- As telas ficam em `web/abertura/NOME-1.webp` e saem do próprio app, com dados fictícios: `node tools/abertura/telas.js [NOME]`, depois de montar o site. Refazer quando a tela mudar; a de provas mostra datas e envelhece. Se uma imagem faltar, o cartão aparece só com os textos.
- O vídeo é `web/abertura.webm` (VP9, 540 × 1170, sem som), copiado para o APK pelo `tools/build_web.py`. Sem internet ele toca do mesmo jeito.
- Se o vídeo não começar em 1,8 s, ou se o celular não tocar o formato, o app abre direto.
- Pessoas, rua e pódio são gerados por `tools/abertura/gen_abertura.py` (instruções no começo do arquivo). O gerador para com erro se algum corredor encostar na linha antes do tiro. O corpo vem do MakeHuman, em CC0 (`docs/licencas/MakeHuman-CC0.txt`); nenhuma pessoa real aparece.
- Ao mudar o tempo de uma cena, acertar também `TIRO`, `T1`, `TE`, `TF`, `TC`, `T2` e `FIM` no bloco `abertura95` de `web/saude.html`, que comanda o som, o logo e os fogos do Ano Novo.

## Som da abertura (ciclo 170)

- Um toque a cada luz, tiro de largada, passos e vento na corrida, palmas da torcida, acorde na chegada e nos pódios. A versão curta usa os sons da cena da vez e dos pódios (até a beta.86 ela saía muda, por uma falha). É gerado na hora pelo aparelho, sem arquivo de áudio.
- Não toca com o celular no silencioso ou só vibrando, com música tocando nem em ligação (`soundOk` no Android). Pular a corrida corta o som.
- Desliga em Aparência › Som na abertura. No navegador, a maioria bloqueia som antes do primeiro toque, e a abertura fica muda.

Testes: bloco `primeiros_minutos` em `tests/test_regressoes.py`; blocos `tour` e `som_abertura` para as duas partes do ciclo 170.
