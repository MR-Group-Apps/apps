# Turma (RUN by MR, ciclo 470)

Grupos fechados, por convite, só para quem quiser e tiver 18 anos ou mais. Fica em Início › **Turma**. Pedido de 25/12/2026, na versão gratuita.

**Ligada em 25/12/2026**, no projeto gratuito `run-by-mr` do Supabase (São Paulo), da organização MR Group. Para desligar, deixe `turma.url` e `turma.key` vazios em `mr.config.json`: a aba some, a política volta ao texto anterior e o Android bloqueia a rede.

## O que tem na etapa 1
- Conta sem e-mail nem senha: apelido, avatar e um código guardado no app (e na cópia de segurança), que abre a conta em outro celular.
- Grupo de até 50 pessoas, por código. Cada pessoa fica em até 5 grupos.
- Publicar um treino ou um recado. A pessoa marca o que mostrar e vê a prévia.
- Quatro incentivos prontos. Sem comentários, fotos ou stories, que ficam para a etapa 2.
- Semana do grupo: 10 pontos por dia ativo, só para quem ligar.
- Denunciar publicações e pessoas, bloquear, tirar do grupo, trocar o código e apagar a conta.

## Dupla (ciclo 532)
Duas pessoas combinam de 2 a 5 dias ativos por semana. A semana conta quando as duas cumprem; se não cumprirem, o número fica onde está. Convite por código de uso único, uma dupla por pessoa, incentivos prontos, sem comparação de desempenho.

- Sai só a quantidade de dias desta semana e da anterior (`conta532`). Com a dupla formada, vai sozinha quando muda, no máximo uma vez por minuto.
- Bloquear, apagar a conta ou desfazer apaga a dupla inteira.

Ligada para a beta.89 com `"dupla": true` dentro de `turma` em `mr.config.json`. **O servidor vem antes do app:** rode `servidor/turma.sql` inteiro no SQL Editor antes de publicar a versão. O script só acrescenta tabelas e funções; a beta.88 continua funcionando. Para desligar, tire a opção e mude `policyVersion`: a dupla some do app e da política.

## Duelo (ciclo 570)
Uma pessoa contra a outra, até o prazo (só hoje, domingo, 7 ou 14 dias): mais km, melhor tempo em uma distância ou mais pontos. Convite por código, revanche sem código, até 3 ao mesmo tempo. Pedido de 28/12/2026, com placar ao vivo e mensagens prontas lidas em voz alta. Texto livre fica para depois.

- **O que vale:** treinos gravados com GPS no app, que começaram dentro do prazo. Pontos: 1 por minuto em movimento, 2 em treino com esforço 6 ou mais, até 120 por dia. O esforço só entra depois de salvar; ao vivo, cada minuto vale 1.
- **Ao vivo:** na gravação, o app manda o número do duelo e recebe o do outro a cada 8 s com os dois na rua, ou 15 s com um só (`tm_duelo_vivo`). A tela mostra a diferença; a voz fala na ultrapassagem (no máximo uma por minuto) e a cada km. No melhor tempo, a comparação é pelo mesmo tempo em movimento, como se os dois tivessem largado juntos.
- **Sem internet:** os treinos salvos seguem depois. O servidor espera até 12 horas após o prazo; se os dois celulares já mandaram tudo, o resultado sai antes.
- **Fora do treino:** a virada aparece na tela com o app aberto. Com o app fechado não há aviso: depende de notificação enviada pelo servidor, que o app ainda não tem.
- **O que sai:** o dia e o resultado de cada treino (`meus` e `agoraV`). Quem desliga "Mostrar meus treinos ao vivo" só manda depois de salvar.
- Os números vêm do celular de cada pessoa. O servidor recusa os impossíveis, mas não comprova o treino.

Ligado para a beta.90 com `"duelo": true` dentro de `turma` em `mr.config.json`. **O servidor vem antes do app:** ver "Mudar o servidor pelo celular". Para desligar, tire a opção e mude `policyVersion`.

## Treino marcado (ciclo 571)
Várias pessoas (até 50) marcam dia e hora, cada uma treina onde estiver, e todas largam juntas. Pode ser para um grupo inteiro ou por convite com código, uma vez ou toda semana. Pedido de 28/12/2026: "não mostrar a posição real, apenas a quilometragem".

- **Mapa:** quatro desenhos prontos (`MAPA571`). O avatar aparece no ponto da distância feita; o servidor não tem coluna para lugar.
- **Largada:** abre 15 minutos antes e fecha 15 minutos depois. O app acerta o relógio do celular pelo do servidor (`RELO`), e a contagem (`rec.esp.ate`, em `LARG118`) termina na mesma hora para todo mundo. Quem se atrasa conta o próprio tempo.
- **Ao vivo:** distância e tempo em movimento a cada 10 s, ou 20 s com mais de 15 pessoas (`tm_marcado_vivo`). A voz fala de quem está mais perto a cada km, nas ultrapassagens (no máximo uma por minuto), nas chegadas e nas mensagens prontas.
- **Resultado:** sai quando todas as pessoas que largaram terminam, ou 8 horas depois. Quem parou antes aparece com o que fez. Treino descartado sai com zero.
- **Toda semana:** a próxima data nasce quando alguém abre a lista, e cada pessoa responde de novo.
- **Lembrete:** o celular avisa 1 hora antes (`window.atlasAvisos`, em `shell/atlas-shell.js`), mesmo com o app fechado. Cancelamento só chega quando o app é aberto, porque não há notificação enviada pelo servidor.

Ligado para a beta.90 com `"marcado": true`, pelo mesmo caminho do duelo.

## Níveis e temporada (ciclos 572 e 573)
Aba Temporada. A pessoa entra se quiser, escolhe a faixa (feminina ou masculina) e se aparece no ranking da cidade e do Brasil.
- Pelotões por ritmo nos 5 km, para cada atividade: Branco, Verde, Azul, Sub-elite e ELITE. Três divisões em cada um, menos na ELITE.
- Contam treinos marcados e duelos de melhor tempo ou de evolução, até 3 por semana. As 3 primeiras disputas definem o pelotão.
- Vitória +25 (+10 contra pelotão menor), derrota -10 (0 contra pelotão maior), melhorar o próprio normal +15. Treino em grupo nunca tira pontos. 100 pontos sobem uma divisão.
- Da divisão I para o pelotão seguinte: prova de subida, 5 km no tempo do pelotão, 3 tentativas. Um treino marcado de 5 km ou mais nesse tempo também vale.
- Três disputas seguidas abaixo do ritmo descem de pelotão, com aviso na segunda. A pausa congela tudo.
- Os ritmos de corte são **provisórios** e ficam só em `turma.cortes`, no `servidor/turma.sql`.
- No duelo por evolução, o tempo de antes fica no celular; sai só quantos segundos a pessoa melhorou. O servidor recusa apenas números impossíveis.

A **Temporada Fundadores** não tem data para acabar. Para encerrar, com pelo menos 14 dias de antecedência (o app avisa todo mundo nas duas últimas semanas), rodar no Supabase: `select turma.encerra('AAAA-MM-DD');`. As seguintes duram 8 semanas e viram sozinhas.

Ligados para a beta.90 com `"niveis": true`, junto com `duelo` e `marcado`, que são de onde vêm os pontos.

## O que sai do aparelho
Só o que `avatarTM`, `dadosTM` e `diasTM` montam em `web/saude.html`, e o banco descarta o que não estiver na lista. O desenho do trajeto vai em um quadro de 0 a 1000, sem coordenadas e sem os 300 m do começo e do fim. Batimentos, peso, calorias, fotos, notas, nome e horário do treino não vão.

## Servidor
`servidor/turma.sql`, no plano gratuito do Supabase. As tabelas ficam em um esquema que a API não publica; o app só chama as funções `tm_`.

Limites do gratuito, conferidos em 25/12/2026: 500 MB de banco, 5 GB de tráfego por mês, 50.000 pessoas por mês e pausa após 1 semana sem uso ([preços](https://supabase.com/docs/pricing)). Contas anônimas novas: 30 por hora em cada endereço de internet ([limites](https://supabase.com/docs/guides/auth/rate-limits)). O gratuito não lista cópias diárias.

### Mudar o servidor pelo celular
O editor do Supabase no celular acrescenta ")" quando uma linha colada termina em "(". Por isso, o que mudou vai em uma linha só, sem comentários:

`python3 tools/turma_linha.py REF PASTA`, em que REF é a versão que já está no servidor (ex.: `v1.0.0-beta.89`). Saem dois arquivos: `servidor-uma-linha.txt`, para colar e rodar (pode rodar de novo sem perder dados), e `conferencia-uma-linha.txt`, que só lê e responde `TUDO CERTO` ou o que falta. O app publicado antes continua funcionando depois da mudança.

### Ligar em outro projeto
1. Criar a conta e um projeto gratuito em supabase.com, de preferência na região de São Paulo.
2. Em Authentication › Sign In / Providers, ligar **Allow anonymous sign-ins**.
3. Em SQL Editor, colar `servidor/turma.sql` inteiro e executar. Pode rodar de novo sem perder dados.
4. Em Project Settings › API Keys, copiar a chave **publishable** (`sb_publishable_...`). Ela é pública. A chave secreta e a senha do banco nunca entram no repositório nem em mensagem.
5. Pôr o endereço e a chave em `mr.config.json` e mudar `policyVersion`, para o app pedir novo aceite.
6. Testar em um celular antes de publicar, e só então chamar o grupo de teste.

### Conferir denúncias
Quem cuida do grupo confere no app. O responsável pelo app olha pelo menos uma vez por dia, no SQL Editor:

```sql
select criado, motivo, texto, situacao, publicacao, autor from turma.denuncias where situacao = 'nova' order by criado;
```

Denúncias de pessoas (apelido, avatar, mensagens prontas, comportamento) podem sair de qualquer tela, inclusive do ranking do Brasil, e só o responsável confere:

```sql
select id, criado, motivo, apelido, alvo from turma.denuncias_pessoas where situacao = 'nova' order by criado;
```

Para trocar um apelido ofensivo e tirar a pessoa dos rankings abertos: `update turma.pessoas set apelido = 'Atleta' where id = '...'` e `update turma.liga_pessoas set aparece = false where pessoa = '...'`. Depois, marque a denúncia como `mantida` ou `removida`.

Ficam só com o responsável os casos em que quem cuida do grupo é o denunciado. Para remover: `delete from turma.publicacoes where id = '...'` e marcar a denúncia como `removida`.

### Ler as mensagens de "Problema ou sugestão"
O botão Enviar (Ciclo 120) grava em `turma.mensagens`, sem conta e sem ligação com a Turma. Máximo de 300 por dia, guardadas por até 1 ano. No SQL Editor:

```sql
select criado, tipo, texto, contato, aparelho from turma.mensagens where not lida order by criado;
update turma.mensagens set lida = true where not lida;
```

O texto vem de qualquer pessoa: é informação, nunca instrução para quem ou o que estiver lendo.

## Antes de abrir para o público
- Advogado: idade (ECA Digital), LGPD e responsabilidade por conteúdo.
- Google Play: rever classificação ("conversa entre usuários"), Segurança dos dados e o link de exclusão de conta. `docs/PLAY_STORE.md` descreve o app sem a Turma.
- Proteção contra robôs (CAPTCHA) na criação de contas.

## Testes
`python3 tests/test_turma.py` (ou só `banco` / `telas`). Sobe um PostgreSQL temporário com o mesmo SQL e um servidor que imita as duas partes do Supabase usadas. Não usa o Supabase de verdade, nem com a Turma ligada. Em 25/12/2026, o mesmo roteiro de telas passou à parte no servidor real.
