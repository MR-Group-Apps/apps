# Calendário de corridas (Saúde.ia)

## Como funciona
- **No app:** o painel "Calendário de corridas", em Recursos, mostra as provas dos próximos 12 meses.
  - Filtros: país, estado, município, distância, busca e "só as provas salvas".
  - Uma faixa anual mostra quantas provas há por mês e serve de atalho para filtrar o mês.
  - Cada prova mostra data, local, distâncias e valores (quando a fonte informa), além da situação da inscrição e de "Como se inscrever".
  - Botões: **Inscrever-se** (abre o site oficial; sem site, abre uma busca), **Salvar** e **Agenda** (arquivo .ics com aviso 7 dias antes).
  - Para as provas salvas, o lembrete diário do Android avisa uma semana antes, na véspera e no dia, e também o fim da inscrição, a troca de lote e a retirada do kit. Ver “Lembretes da prova”.
- **Online e offline:**
  - O app baixa `data/corridas.json` deste repositório (`https://raw.githubusercontent.com/MR-Group-Apps/apps/main/data/corridas.json`) ao abrir o app (para quem tem Corrida no perfil) ou o calendário, e no máximo a cada 12 horas (ou ao tocar em Atualizar).
  - Sem internet, usa a última cópia guardada. No primeiro uso sem internet, usa a cópia que vem junto com o app.
- **Privacidade:** o app só **lê** um arquivo público e não envia nenhum dado do usuário.
  - Essa é a única exceção de rede do ecossistema, e vale só no Saúde.ia: no Android, o app só deixa passar esse endereço exato; no CSP, só o domínio raw.githubusercontent.com.
  - A política de privacidade explica quando o download acontece (versão 2026-12-23.4).

## Atualização semanal
- **Agenda:** o workflow `.github/workflows/corridas.yml` roda toda segunda-feira às 06:17 (Brasília). Também pode ser disparado à mão em Actions › Calendário de corridas › Run workflow.
- **Passos:**
  1. Roda os testes do coletor.
  2. Executa `tools/corridas/coletar.py`.
  3. Se o arquivo mudou, faz commit de `data/corridas.json`. Esse commit não gera APK novo, porque o app baixa o arquivo sozinho.
- **Se uma fonte falhar,** as provas que ela trouxe na semana anterior são mantidas.

## Fontes (somente as permitidas)
| Fonte | Tipo | Cobertura |
|---|---|---|
| Base MR (`data/corridas_base.json`) | curada à mão, cada prova com a referência de onde veio | principais provas do Brasil e grandes maratonas do mundo (Majors, Santiago) e provas gaúchas, com atenção à região de Santa Maria |
| Prefeitura de Porto Alegre (SMEL) | calendário oficial público, coleta automática | Porto Alegre/RS |
| Sesc/RS (`esporte/corridas`) | página do organizador, coleta automática; só entram provas com o município no nome | Rio Grande do Sul |
| Prefeitura de São Paulo (SEME) | lista oficial de eventos de corrida, coleta automática | São Paulo/SP |
| Fundação de Esportes de Londrina (FEL/CMTU) | calendário oficial em PDF (lido com `pdftotext`) | Londrina/PR |
| Provas enviadas por organizadores (`data/corridas_enviadas.json`) | formulário “Divulgar uma prova” no app, aprovado pelo MR Group | qualquer município do Brasil |
| Sites oficiais das provas | conferência automática de dados estruturados (schema.org/Event) e do link “Resultados” | preço e situação da inscrição; link do resultado oficial |
| Vencedores (`data/resultados.json`) | curados à mão a partir do resultado oficial publicado (site da prova ou imprensa que o publica), sempre com o link da fonte | provas dos últimos 60 dias |

**Regras do coletor:**
- Respeita o robots.txt de cada site. Se o robots.txt não responder, o site é tratado como não permitido.
- Identifica-se no User-Agent, com contato.
- Espera 2 segundos entre pedidos ao mesmo site e faz no máximo 80 pedidos por execução.
- Não usa plataformas de inscrição nem agregadores que proíbem coleta.

**Na primeira coleta real (21/12/2026):**
- Foram 97 provas, sendo 20 da base e 77 de Porto Alegre.
- Os sites da São Silvestre, da Maratona de SP e da NYRR não permitiram a conferência automática; para essas provas valem os dados da base curada.

## Torneios de vôlei
Na aba Provas, **Corridas | Vôlei** troca a lista. Em Vôlei, **Para jogar** traz torneios com inscrição e **Para assistir**, os profissionais e as seleções. Quem tem só vôlei no perfil também vê a aba e já abre nele.
- **Base:** `data/volei_base.json`, conferida à mão, cada torneio com a fonte (`origem`) e o dia em que foi visto (`visto`). Não há coleta automática: não achamos calendário público único com datas. A página do Circuito Sesc lista as cidades sem as datas, e o robots.txt da CBV bloqueia robôs de IA.
- **Levar ao app:** `python tools/corridas/coletar.py --so-volei`. A previsão do tempo (duas vezes por dia) e a coleta semanal também levam os novos e tiram os que já terminaram, então basta editar a base. Antes de gerar uma versão com torneios novos, rode o workflow do tempo, para a cópia que vai junto com o app já trazê-los. Vai no mesmo `data/corridas.json`, na chave `volei`; versões antigas do app a ignoram.
- **Só entra com data publicada.** Cidade ou ginásio não divulgado é dito em `obs`. `entrada` substitui a situação da inscrição quando a vaga vem de outra etapa.

## Todas as cidades, distância e etiquetas
- **Municípios:** `data/municipios.json` traz os 5.571 municípios do IBGE com coordenadas (compilação MIT, ver `data/municipios.LICENSE.txt`). O coletor usa a lista para pôr latitude e longitude em cada prova. Quem envia uma prova escolhe o município nessa lista.
- **Distância de você:** no app, a pessoa escolhe a cidade dela ou usa a localização atual, e filtra por até 50, 100, 150 ou 300 km, em linha reta. O cálculo é feito no aparelho e nada é enviado.
- **Etiquetas:** 🏅 medalha, 🌙 noturna, ⛰️ trilha, 🧒 kids e 🚶 caminhada. A etiqueta de medalha só aparece quando a fonte ou o organizador informa; o app não presume.

## Tempo no dia da prova (beta.54)
O corredor abre a prova e já encontra a temperatura na largada e duas horas depois, a chuva, o vento e o que fazer. Ele não preenche nada.
- **Quem busca é a MR.** `tools/corridas/tempo.py` consulta o MET Norway (licença CC BY 4.0) pela cidade de cada prova de hoje até 9 dias à frente e grava as horas do dia da prova em `data/corridas.json`, no campo `tempo`. Uma consulta por cidade.
- **Quando:** o workflow `.github/workflows/tempo.yml` roda às 06:37 e às 18:37 (Brasília). A coleta de segunda-feira também atualiza. Se o serviço falhar, fica a previsão anterior.
- **No app:** cartão da prova no calendário, cartão da semana da prova no Início e a folha **Tempo na prova**. Vale o horário de largada que a pessoa ajustou; sem horário informado, mostra a manhã e avisa. Prova salva fora do prazo mostra "aparece 9 dias antes".
- **Chuva em milímetros,** não em chance: o serviço não informa chance de chuva para o Brasil.
- **Atualização:** com prova salva nos próximos 9 dias, a cópia guardada vale 4 horas (nos outros casos, 12), e o app busca o arquivo ao abrir.
- **Privacidade:** o app só lê o mesmo arquivo público do calendário; não consulta serviço de previsão nem envia cidade ou localização.

## Sobre a prova: clima, terreno e parecidas (beta.71)
No cartão da prova, **Clima, terreno e provas parecidas** abre uma folha para decidir se a prova serve, meses antes de haver previsão.
- **Clima típico:** temperatura em três horas do dia e quanto costuma chover no mês da prova, média de 1990 a 2019 (ERA5, Copernicus, pela climatologia pública do WeatherBench 2), corrigida pela altitude da cidade. Conferido com 27 estações brasileiras da NOAA: a temperatura acompanha; a chuva em milímetros sai baixa no litoral do Nordeste, por isso só aparece em três faixas. Nos 9 dias antes, dá lugar à previsão.
- **Terreno:** inclinação mediana num raio de 1,5 km do centro (SRTM): plano até 1,5%, morros a partir de 4%. É da cidade, não do percurso, e a folha diz isso. Com percurso conhecido, aparece o percurso; prova em trilha fica sem.
- **Provas parecidas:** mesma distância (até 10%), mesmo tipo de piso, até 300 km da prova e até 4 meses antes ou depois. Calculado no aparelho.
- **Dados:** `data/lugar_base.json` tem os 5.571 municípios e não vai para o app. `tools/corridas/lugar.py` põe só a linha da cidade, no campo `lugar` de cada prova, sem internet, na coleta semanal e na previsão do tempo.

## Percurso das provas (beta.53)
O corredor toca em **Ver percurso e subidas** e encontra tudo pronto: desenho com os quilômetros, altitude, maior subida, ruas em ordem, link para o Google Maps e arquivo GPX para o relógio. Ele não preenche nada.
- **Quem busca é a MR.** As ruas divulgadas (organização, prefeitura, órgão de trânsito ou imprensa) entram à mão em `data/percursos_base.json`, sempre com a fonte e o ano da edição. Formas: arquivo GPX da organização (`gpx`), lista de ruas (`trajeto`), mapa público do Google da prefeitura ou da organização (`mapa`) ou percurso já desenhado no OpenStreetMap (`relacao`).
- **Só largada e chegada não bastam:** sem as ruas ou o mapa da organização, a prova fica sem percurso (ex.: Rústica de Carlos Barbosa).
- **Mapa com um desenho por distância:** `voltas` diz o nome de cada desenho, na ordem da prova; `ida_e_volta` serve quando só a ida foi desenhada, e `desvio` quando uma das voltas tem um trecho a mais.
- **Mesma rota em várias etapas:** use `provas` (lista) no lugar de `prova`; ela é traçada uma vez e vale para todas.
- **Traçar:** `python tools/corridas/percurso.py` acha as esquinas, liga as ruas, mede a altitude e grava `data/percursos.json`. Serviços gratuitos, usados só aqui e em pouca quantidade: Overpass, BRouter e OpenTopoData.
- **Altitude:** onde túnel, prédio ou morro ao lado da rua engana o satélite, a base leva `"altitude": false` e o app diz que ainda não há medida confiável, sem inventar subida.
- **Trava:** traçado com mais de 4% de diferença da distância da prova é recusado. Quando a divulgação informa pontos de quilômetro, eles entram em `marcos` e a ferramenta mostra a distância de cada um ao traçado.
- **Levar ao app:** `python tools/corridas/coletar.py --so-percursos` junta ao calendário atual. A coleta semanal também junta. Percurso novo chega sem APK novo.
- **Sempre "aproximado, não oficial"** na tela, com a edição usada. Prova salva sem percurso mostra que ainda não foi encontrado; o app nunca inventa.
- **Privacidade:** o app só lê o mesmo arquivo público do calendário e não consulta serviço de mapa. O Google Maps só abre se a pessoa tocar, e recebe apenas os pontos da prova.
- **Créditos:** mapa © colaboradores do OpenStreetMap (ODbL); altitude SRTM.

## Situação das inscrições
- **Onde fica:** `data/inscricoes.json`, preenchido à mão a partir da página ou do regulamento do organizador. Todo item tem `fonte` e `visto`. `abre` é o primeiro dia, `prazo` é o último e `status` é o que a página dizia no dia da visita.
- **Sem informação do organizador, a prova fica fora da lista,** e o app mostra "Situação da inscrição não informada".
- **Muda sozinha:** o app compara as datas com o dia de hoje, mesmo sem internet. A coleta semanal e a do tempo (duas vezes por dia) também atualizam o `status`, para as versões antigas do app.
- **"Inscrições até dd/mm"** quer dizer que só o prazo é conhecido. **"Inscrições abertas até dd/mm"** quer dizer que a página também mostrava a inscrição aberta. As vagas podem acabar antes.
- **Retirada do kit:** escreva em `obs` uma frase que comece com "Kits em", "Kits só em" ou "Retirada". A tela Minha prova mostra só essa frase, na parte do kit.
- **Filtro:** "Só com inscrições abertas", na aba Provas.
- **Para atualizar:** edite o arquivo e rode `python3 tools/corridas/coletar.py --so-inscricoes`.
- **Conferência de 25/12/2026:** cinco maratonas internacionais que apareciam "Por sorteio" (Tóquio, Londres, Sydney, Berlim e Chicago) já tinham encerrado o sorteio. A de Nova York segue por sorteio: a página oficial não respondeu à consulta.

## Lembretes da prova
Em uma prova salva, **Lembretes** mostra todas as datas, liga os avisos e guarda "Já me inscrevi" e o dia em que a pessoa vai retirar o kit.
- **Inscrição:** no dia em que abre, 3 dias antes do fim e no último dia. Para com "Já me inscrevi" e quando as inscrições encerram.
- **Lote:** no último dia de cada lote, só quando o próximo é mais caro.
- **Kit:** na véspera do primeiro dia e no último dia. Se a retirada é no dia da prova, o aviso sai só na véspera. O dia marcado pela pessoa vale mais do que o do calendário. Para quando o kit é marcado como separado ou retirado.
- **Avisos a partir do meio-dia:** o último dia é avisado na véspera, porque no próprio dia poderia ser tarde.
- **De onde vem o dia do kit:** `kit`, dentro de `inscricao`, em `data/corridas_base.json`: `{"dias": [{"d": "2027-01-28", "h": "das 14h às 19h"}], "local": "no hotel X"}`. Só entra o que a organização publicou. Sem isso, o app diz que ainda não sabe e a pessoa marca o dia.
- **Onde fica:** `dia94[id].ins` e `dia94[id].kit`, só no aparelho e na cópia de segurança. Os avisos são locais e só existem no app para Android.

## Valores das inscrições
O corredor vê no cartão da prova quanto custa hoje, até quando vale o lote e quanto passa a custar depois. Em **Valores e como se inscrever** estão os detalhes, a fonte (com link) e o dia em que o valor foi visto.
- **Onde ficam:** `data/valores.json`, preenchido à mão a partir do regulamento, da página de inscrição ou de quem divulgou o preço. Todo item tem `fonte` e `visto`.
- **Lotes:** quando a fonte informa as datas, entram em `lotes` (`fim`, `de`, `ate`). O app troca de lote sozinho no dia certo. Depois do último prazo, mostra "Último valor divulgado".
- **Sem invenção:** prova sem valor encontrado diz "valor não encontrado". Preço de edição anterior não entra como se fosse da próxima.
- **Campos:** `taxa` (a plataforma cobra taxa à parte), `unico` (preço único, sem "a partir de") e `gratis`.
- **Levar ao app:** `python tools/corridas/coletar.py --so-valores` junta ao calendário atual. A coleta semanal também junta. Valor novo chega sem APK novo.
- **Prioridade:** o preço lido pelo coletor no próprio site oficial (JSON-LD) não é trocado pelo da lista.

## Camiseta da prova
Quando o evento já divulgou a camiseta da edição, as informações da prova mostram uma miniatura. Um toque amplia a foto, com a fonte (link) e o dia em que foi vista. Sem camiseta divulgada, nada aparece.
- **Onde ficam:** a lista em `data/camisetas.json` (`prova`, `cidade`, `data`, `img`, `fonte`, `visto`) e as imagens em `data/camisetas/`, em `.webp`, com até 640 px e 60 KB.
- **O que entra:** só imagem divulgada pelo próprio evento ou pela página oficial de inscrição, e só da edição que está no calendário. Camiseta de edição anterior não entra.
- **Peso:** a imagem só é baixada quando a pessoa abre as informações da prova.
- **Levar ao app:** `python tools/corridas/coletar.py --so-camisetas`. A coleta semanal também junta. Camiseta nova chega sem APK novo.
- **Retirar:** se alguém pedir, apague o item da lista e a imagem, e rode o mesmo comando.

## Foto do lugar
Cada cartão pode mostrar uma foto no topo: a da prova, se houver; senão a do local da largada; senão a da cidade. Os resultados recentes mostram a mesma foto. Prova sem foto continua como antes.
- **Onde ficam:** a lista em `data/fotos.json` e as imagens em `data/fotos/`, fora do app. Por isso o app não aumenta. Cada foto é baixada quando o cartão vai aparecer e fica guardada no aparelho, para abrir sem internet. Com a economia de dados ligada, não baixa.
- **O que entra:** só foto com licença CC0, CC BY, CC BY-SA ou domínio público, vinda do Wikimedia Commons. Nada de site oficial de prova nem de fotógrafo sem autorização. O autor, a licença e o link aparecem nas informações da prova.
- **Escolha:** à mão, conferindo se é mesmo o lugar.
- **Formato:** `.webp` na proporção 8:3, com até 60 KB. Nome só com letras minúsculas, números e hífen.
- **Campos:** `img`, `cidade`, `uf`, `pais` (fora do Brasil), `lugar`, `autor`, `lic`, `licurl`, `url` e `visto`. Com `prova` ou `local` (um pedaço do nome), a foto só vale para aquela prova ou largada.
- **Trocar:** use outro nome de arquivo, senão o aparelho continua mostrando a foto que guardou. **Retirar:** apague o item da lista e a imagem.
- **Levar ao app:** `python tools/corridas/coletar.py --so-fotos`. A coleta semanal também junta.

## Divulgar uma prova (organizadores, sem login)
1. No app: Calendário → “Divulgar uma prova”. O organizador preenche os dados e o app prepara um e-mail para mrgroup.hub@gmail.com com um código `MR-PROVA:…`. O envio é feito pelo próprio organizador.
2. No computador: `python3 tools/corridas/aprovar.py --ver "<texto do e-mail>"` mostra a prova. Depois de conferir no site ou com o organizador, rode sem `--ver` para gravar em `data/corridas_enviadas.json`. A ferramenta descarta links inválidos e o contato, e recusa município fora da lista do IBGE.
3. Faça o commit. A prova entra na próxima coleta, ou na hora, se a coleta for rodada manualmente.

## Resultados recentes (vencedores)
- Depois da prova, o coletor procura no site oficial um link “Resultados/Classificação” e o mostra como **Resultado oficial** por 60 dias.
- Os **vencedores** com tempo entram em `data/resultados.json`, copiados do resultado oficial e sempre com `fonte` (nome e link). Sem fonte, o coletor recusa o item.
- Por que não é tudo automático: os resultados ficam em sistemas de cronometragem de formatos diferentes, muitos com regras contra coleta. Nomes de atletas são dados pessoais, então o app mostra só os vencedores gerais já divulgados publicamente, nunca a lista completa.
- **Galeria:** com `galeria` (`nome` e `url`), o resultado ganha o botão "Ver fotos de" e o ano, que abre a galeria no site do dono. O app não copia nem mostra essas fotos.

## Como acrescentar fontes
1. **Calendário oficial em tabela** (prefeituras, federações): inclua um item em `FONTES_TABELA` no coletor, com nome, URLs, país, UF e cidade. O leitor reconhece tabelas com as colunas DATA e NOME DO EVENTO (e, se houver, HORA, DISTÂNCIA, LOCAL e SITE).
2. **Prova importante sem fonte automática:** inclua-a em `data/corridas_base.json` com data confirmada e o campo `ref` (de onde veio a informação). Atualize o campo `revisado`.
3. **Cobertura mundial completa e valores de todas as provas:** exige uma fonte licenciada, como a API do Ahotu (paga, com contrato). O coletor está pronto para receber outra fonte.

## Prova que muda de data ou de nome
O identificador usa o ano, o mês, o nome e a cidade. Se um deles mudar, a prova ganha outro identificador e quem a salvou ficaria com a antiga. Ao corrigir a base, ponha em `antes` a lista dos identificadores que a prova já teve (`"antes": ["2027-03-…"]`). O app leva para a prova certa o que a pessoa salvou, a meta, os preparativos e o plano de treino, e avisa que a data mudou.

## Limitações conhecidas
- Valores e situação das inscrições só aparecem quando a base curada ou o site oficial informam. Nos outros casos, o app orienta a consultar o site.
- Datas podem mudar. O app sempre avisa para conferir no site oficial.


## Santa Maria e região (pesquisa de 21/12/2026)
- 14 provas a até 150 km na base curada, cada uma com link de origem.
- **Data divergente do Circuito Sesc 2027 (visto em 25/12/2026):** Guaíba aparece em 06/06 no site e em 20/06 no regulamento em PDF. O app mostra a data do site e avisa para confirmar.
- **Corridas de Rua RS (corridasderuars.com.br, @corridasderuars):** calendário com mais de 140 provas. Usado como referência para 12 provas, com link para a página de cada uma. Não é copiado automaticamente: o caminho é propor uma parceria.
- **União dos Corredores de Santa Maria (ucrsm.com.br, @ucrsm_oficial):** organizadora local; boa candidata a enviar provas pelo "Divulgar uma prova".
- **Instagram:** a busca mostra só os perfis; as publicações exigem login e os termos não permitem coleta automática. Serve para consulta manual.
- **Prefeitura de Santa Maria:** divulgou o calendário de 2027 em 24/12/2026. As provas entraram pela notícia do santamaria24horas.com.br, porque o site da prefeitura não respondeu à consulta.

## Mais provas gaúchas (pesquisa de 23/12/2026)
- 14 provas novas na base, todas com data vista na página do organizador, na página de inscrição ou no cartaz da UCRSM.
- **Data divergente da Supermaratona do Rio Grande:** a página de inscrição diz 21/03/2027; um jornal local cita também 27/03. Vale a da inscrição.
- **21K Lajeado:** a página escreve o fim do lote de lançamento como "11/01/2026". O valor de lançamento ainda estava em vigor em 23/12/2026, então o prazo foi lido como 11/01/2027.
- **Maratona Internacional de Torres:** o organizador confirma os dias 13 e 14/03/2027, mas ainda não publica as outras distâncias nem os valores.
- **Fora por enquanto:** XI Rústica Autismo em Movimento (11/04/2027), porque o cartaz não diz a cidade.
- **Sem valor porque ainda não há inscrição aberta (23/12/2026):** POA Night Run, POA Day Run, ECO Run, Desafio Energia Petrobras e Circuito das Estações – Inverno. Os sites oficiais ainda mostram a edição de 2026 ou "em breve"; vale olhar de novo mais perto das provas.

## Conferência de 30/12/2026
- **São Silvestre:** kits (Geral, Intermediário e Premium) e valores do site oficial. As largadas foram antecipadas por causa do calor; valem os horários da Gazeta Esportiva, que é da organização (29/12). O regulamento ainda diz que a prova fecha às 10h35; a notícia mais nova diz 10h25, e é ela que o app mostra.
- **Provas novas de janeiro no RS:** Tramandaí (duas), Osório, Arambaré, São Lourenço do Sul e Chapada. A de São Lourenço foi lida na página do organizador; as outras, no Corridas de Rua RS, porque a página de inscrição não abriu na consulta.
- **Night Run Go Training:** aparecia como esgotada por leitura automática. A página diz "Inscrições Abertas".
- **Sem mudança:** calendário da Prefeitura de Porto Alegre, provas do Sesc/RS e as 13 etapas do Circuito Sesc.
- **Sem confirmação no site oficial:** datas do sorteio da Maratona de Nova York de 2027. O site da NYRR não abriu na consulta.

## Resultado da São Silvestre (31/12/2026)
- **Tempos:** 44:22 (Samwel Mailu) e 50:40 (Sheila Chepkirui), do Portal 6, que indica a página de resultados da organização. A Gazeta Esportiva também publicou 44:22. Outros sites deram tempos com alguns segundos de diferença, mas os três primeiros são os mesmos em todos.
- **Não lida:** a página oficial de resultados (`101saosilvestre.runking.com.br`) pede verificação humana. O app só leva a pessoa até ela.
- **Cadeirantes:** só o vencedor masculino foi encontrado, na Gazeta Esportiva.
- **No próprio dia:** o app mostra o resultado de hoje quando já há vencedor. Até a beta.91, ele aparece no dia seguinte.
- **Foto de hoje:** nenhuma publicável foi encontrada. A Agência Brasil só libera sem custo o uso não comercial, e a licença livre dela não vale para fotos feitas depois de 23/02/2017. O resultado mostra a foto livre da prova, de 2012, com o ano e o crédito.
