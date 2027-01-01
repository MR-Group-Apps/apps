# Temporada em episódios (RUN by MR, ciclo 700)

Pedido de 31/12/2026: reter o público com algo diferente, sem perder a essência do app, que é treinar e depois mostrar na rede social. Cada treino vira um episódio, com um vídeo para postar. O fim de um episódio anuncia o próximo.

## Como funciona
- Fica no Início, na linha dos episódios, em Compartilhar e no resumo do treino que acabou de ser salvo.
- A pessoa dá um nome à temporada e escolhe o final: 8, 12 ou 20 episódios, ou uma prova salva.
- O último treino, se for dos últimos 7 dias, já é o episódio 1. Vale qualquer esporte, a partir de 5 minutos ou de 1 km.
- Não há prazo nem cobrança: a temporada espera, e descansar não quebra nada.
- Só uma temporada aberta por vez. As anteriores continuam na mesma tela.

## O vídeo
15 segundos, em pé, 1080 × 1920, sem som. Usa o gravador do vídeo do avatar (ciclo 690): tudo é feito no aparelho, e nada é enviado.

1. **Abertura:** nome da temporada, número e título do episódio, com a foto do treino, se houver.
2. **O treino:** o avatar corre o trajeto, ou uma pista. Em esporte sem distância, ele comemora com o tempo.
3. **O gancho:** "No próximo episódio", com o próximo treino do plano. No último, "Fim da temporada" e os totais.

- **Título:** sai de um fato do treino (chuva, volta depois de 10 dias, a maior distância, muita subida, outro esporte) e, sem nenhum, de uma frase geral. A pessoa pode trocar.
- **Sem avatar:** um ponto percorre o trajeto.

## Privacidade
Cidade, data, horário, nome da prova e nome da atividade não aparecem. O próximo treino sai sem o dia, porque o vídeo é público, e a tela pede para não escrever dia, hora e lugar. O trajeto sai sem mapa, sem o começo e sem o fim. A foto e o trajeto podem ser desligados.

## Dados
`state.ep700`: `t`, as temporadas (nome, começo, final), e `n`, os títulos que a pessoa mudou. Os episódios são contados a partir das atividades: apagar uma atividade renumera as seguintes. Entra na cópia de segurança.

## Falta
- Testar em um celular Android: tempo para criar e envio ao Instagram.
- Ideias para depois: aviso quando um episódio ficar pronto, e um vídeo com o resumo da temporada inteira.

Teste: bloco `episodios` em `tests/test_regressoes.py`.
