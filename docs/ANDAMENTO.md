# Andamento do trabalho

O RUN by MR é feito com duas contas do Claude, e uma não vê as conversas da outra. Este arquivo é o ponto de encontro. Leia antes de começar e atualize ao terminar.

- **Conta A:** a do projeto "RUN by MR" no Claude.
- **Conta B:** a outra conta.

Este repositório é público. Não escreva aqui dados pessoais, e-mails, senhas nem nada da chave de assinatura.

## Regras

1. **Uma tarefa, uma conta.** Só trabalhe no que está com a sua conta na tabela abaixo. Tarefa sem conta: pergunte ao titular antes de pegar.
2. **Cada mudança em um PR próprio.** Atualize o código a partir da `main` antes de começar e veja os [PRs abertos](https://github.com/MR-Group-Apps/apps/pulls). Nada vai direto para a `main`.
3. **Só a conta A publica.** Versões (`versionName` e etiquetas), servidor da Turma e Play Console ficam com ela. Se a mudança da conta B precisar do servidor ou de uma versão nova, escreva isso no PR.
4. **Este arquivo sempre em dia.** Atualize a tabela no mesmo PR do trabalho: o que foi feito, o que falta e com quem está.

Juntar na `main` precisa do ok do titular e é feito por `git push`, nunca pelo botão do GitHub. Juntar também atualiza o site.

## Situação em 29/12/2026

### Feito
- Beta.91 publicada no GitHub, com a [execução](https://github.com/MR-Group-Apps/apps/actions/runs/52436418508) aprovada.
- Servidor da Turma atualizado para a beta.91.
- Página de excluir conta no ar.
- Beta.91, código 136, no teste interno da Play Store, publicada pelo titular com o `.aab` conferido.
- Ficha da loja e quase todas as declarações salvas. Nada foi enviado para a revisão do Google.
- Versão no nome do `.aab` e conferência no GitHub ([PR 21](https://github.com/MR-Group-Apps/apps/pull/21)).
- Avatar ou silhueta no lugar do Zippi, e opção de não usar avatar ([PR 24](https://github.com/MR-Group-Apps/apps/pull/24)). Já no site; no Android, entra na próxima versão, depois da beta.91.
- Prova híbrida, em Treinos › Força ([PR 23](https://github.com/MR-Group-Apps/apps/pull/23)). Já no site; no Android, entra na próxima versão, depois da beta.91. Ver `PROVA_HIBRIDA.md`.
- Etiqueta com a cidade e as coordenadas nas fotos ([PR 27](https://github.com/MR-Group-Apps/apps/pull/27)). Já no site; no Android, entra na próxima versão, depois da beta.91. Ver `FOTO_COM_DADOS.md`.
- Avatar com proporção de atleta, menos infantil ([PR 29](https://github.com/MR-Group-Apps/apps/pull/29)). No Android, entra na próxima versão, depois da beta.91.
- Avatar com o rosto parecido com o da foto, lido só no aparelho ([PR 30](https://github.com/MR-Group-Apps/apps/pull/30)). No Android, entra na próxima versão, depois da beta.91. Ver `MOTIVACAO.md`, ciclo 640.
- Metas do mês e do ano, ritmo ajustado às subidas e zonas de ritmo ([PR 28](https://github.com/MR-Group-Apps/apps/pull/28)). Já no site; no Android, entra na próxima versão, depois da beta.91. Ver `ATIVIDADES.md`.
- Planos de pedal, treino sugerido do dia e análise de potência ([PR 31](https://github.com/MR-Group-Apps/apps/pull/31)). Já no site; no Android, entra na próxima versão, depois da beta.91. Ver `ATIVIDADES.md`.
- São Silvestre com os kits e as largadas novas, e 6 provas de janeiro no RS ([PR 32](https://github.com/MR-Group-Apps/apps/pull/32)). Só dados: já chega a quem tem o app.
- Foto da prova ou da cidade no calendário ([PR 33](https://github.com/MR-Group-Apps/apps/pull/33)). Já no site; no Android, entra na próxima versão, depois da beta.91. Ver `CALENDARIO_CORRIDAS.md`.
- Resultados da São Silvestre, com a foto livre da prova ([PR 34](https://github.com/MR-Group-Apps/apps/pull/34)) e o botão que abre a galeria de 2026 no site da fonte (PR 35). As telas novas entram no Android na próxima versão, depois da beta.91.
- Vídeo do avatar no trajeto, com o número de peito, para o Instagram ([PR 38](https://github.com/MR-Group-Apps/apps/pull/38)). No Android, entra na próxima versão, depois da beta.91. Ver `MOTIVACAO.md`, ciclo 690.
- Lembretes da prova: fim da inscrição, troca de lote e retirada do kit ([PR 40](https://github.com/MR-Group-Apps/apps/pull/40)). No site ao juntar; no Android, entra na próxima versão, depois da beta.91. Ver `CALENDARIO_CORRIDAS.md`.
- Cartão no Início que mostra as ferramentas do app, uma de cada vez, com "Parar de ver" ([PR 39](https://github.com/MR-Group-Apps/apps/pull/39)), já com "Minha prova" e o vídeo do avatar. No Android, entra na próxima versão, depois da beta.91.

### Em andamento e a fazer

| Tarefa | Conta | Situação |
|---|---|---|
| Beta.92 para a Play Store e o site, com tudo o que entrou depois da beta.91 ([PR 43](https://github.com/MR-Group-Apps/apps/pull/43)) | A | Preparada. Falta o ok do titular para juntar na `main` e enviar a etiqueta |
| Refazer as telas de `docs/loja`, que ainda mostram o Zippi | A | Antes da produção, junto com a troca de "versão beta" |
| Testar o avatar feito com foto em um celular Android, com foto de verdade | Titular | A testar, na próxima versão |
| Testar a Prova híbrida em um celular (voz e tela acesa) | Titular | A testar |
| Vídeo do treino com a tela apagada, para a declaração do serviço em primeiro plano | Titular | A gravar |
| Teste fechado, com pelo menos 12 pessoas por 14 dias seguidos | A | A criar, com o ok do titular |
| Instalação pela Play Store que falha em um celular de teste | A | Em investigação |
| Trocar "versão beta" no app, na política e nas telas da loja | A | Antes da produção; ver `PLAY_STORE.md`, seções 1, 8 e 10 |
| Conferir as metas, o ritmo ajustado e as zonas de ritmo com corridas reais no celular | Titular | A testar |
| Conferir os planos de pedal e a potência com pedais e arquivos reais | Titular | A testar |
| Ao vivo na prova: link para acompanhar quem corre, com narração, torcida e palpites | A | Na `main`, desligado ([PR 36](https://github.com/MR-Group-Apps/apps/pull/36)). Falta testar em um celular com a tela apagada. Ligar depende do ok do titular, do servidor e da ficha da loja. Ver `AO_VIVO.md` |
| Tela "Minha prova" e treino de subida no plano | A | Na `main` ([PR 37](https://github.com/MR-Group-Apps/apps/pull/37)). No Android, entra na próxima versão, depois da beta.91. Falta testar em um celular. Ver `MINHA_PROVA.md` |
| Testar o vídeo do avatar em um celular Android: tempo para criar e envio ao Instagram | Titular | A testar |
| Temporada em episódios: cada treino vira um vídeo de 15 segundos para postar | A | Na `main` ([PR 42](https://github.com/MR-Group-Apps/apps/pull/42)). No Android, entra na versão depois da beta.92. Falta testar em um celular Android. Ver `EPISODIOS.md` |
| Ver os lembretes da prova chegarem em um celular Android | Titular | A testar, na próxima versão |
| Mapa de ruas sem internet | A | Adiado pelo titular em 30/12/2026: o mapa gratuito faria a região vista sair do aparelho |
| Outras funções novas do app | B | Nenhuma registrada; o titular define a próxima |

### Bom saber
- Os commits "Tempo no dia das provas" na `main` são automáticos, duas vezes por dia (`tempo.yml`). O calendário de corridas também se atualiza sozinho, toda segunda-feira (`corridas.yml`). Os dois só mexem em dados, e não vêm de nenhuma das contas.
- Em 29/12, não havia trabalho da conta B em PR aberto. O que não foi enviado ao GitHub não aparece aqui: a conta B precisa conferir e registrar.

## Onde está cada coisa
- `PLAY_STORE.md`: textos e respostas da loja.
- `PUBLICAR.md`: como publicar uma versão.
- `TURMA.md`: servidor da Turma.
