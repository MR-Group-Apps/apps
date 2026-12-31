# RUN by MR na Google Play: textos, respostas e chave

Atualizado em 31/12/2026. As mudanças da beta.91 para a beta.92 foram conferidas no código. Criar o app, aceitar os termos, tratar da chave e enviar arquivos são passos do titular da conta. **Antes de enviar para análise, ver a seção 10.**

## 1. Página da loja

- **Nome (até 30):** RUN by MR
- **Pacote:** `ia.mrgroup.run` (definitivo depois do primeiro envio). **Idioma:** Português (Brasil), pt-BR.
- **Descrição breve (até 80):** Grave treinos, siga planos, ache provas e treine com amigos. Grátis.
- **Categoria:** Saúde e fitness. **Tipo:** app, gratuito.
- **E-mail de contato:** mrgroup.hub@gmail.com
- **Site:** https://mr-group-apps.github.io/apps/
- **Política de privacidade:** https://mr-group-apps.github.io/apps/privacidade.html
- **Exclusão de conta:** https://mr-group-apps.github.io/apps/excluir-conta.html

**Descrição completa (até 4.000):**

> O RUN by MR registra seus treinos e ajuda você a manter a rotina, sozinho ou com amigos. É grátis e não tem anúncios. Só para maiores de 18 anos.
>
> VÁRIOS ESPORTES
> Grave pelo GPS corrida, caminhada, pedal, trilha, cadeira de rodas, handbike e remo. Registre também musculação, natação, yoga, lutas, futebol, vôlei, tênis, basquete e outros.
>
> GRAVE COM A TELA APAGADA
> Distância, tempo e ritmo em letras grandes, com avisos por voz. Uma notificação mostra que a gravação está ativa.
>
> TREINE COM UM PLANO
> Planos de corrida de 3 km à maratona, treinos intervalados e fichas de musculação. Os exercícios de força têm demonstração em 3D.
>
> TREINE COM AMIGOS, SE QUISER
> A Turma é opcional. Crie um grupo por convite, forme uma dupla, desafie alguém para um duelo ou marque um treino em que cada pessoa participa de onde estiver. Os outros veem a sua distância, nunca o lugar.
>
> ENCONTRE PROVAS
> Calendário de corridas de rua com datas, distâncias e link para o organizador. A maioria é do Rio Grande do Sul, com grandes maratonas do Brasil e de fora. Há também torneios de vôlei.
>
> VEJA SUA EVOLUÇÃO
> Trajeto, subidas, parciais, recordes e total por semana. Registre o peso à mão ou com uma balança Bluetooth compatível. Monte o seu avatar.
>
> CONECTE SEU RELÓGIO
> Se você permitir, o app lê do Health Connect os treinos, a distância e a frequência cardíaca que o relógio registrou. Ele não grava nada no Health Connect.
>
> SEUS DADOS
> Os registros ficam cifrados no celular, e não é preciso criar conta para treinar. Só vai para o servidor o que você usa na Turma ou envia em "Problema ou sugestão". Peso, batimentos e localização não vão para esse servidor. O clima é opcional: ao ativar, o app envia só a localização aproximada do início da atividade a um serviço de meteorologia.
>
> REQUISITOS
> A gravação por trajeto precisa de GPS. A leitura do relógio precisa do Android 14 ou mais novo. Cinta cardíaca e balança são opcionais e precisam ser Bluetooth.
>
> O RUN by MR não é um dispositivo médico. Ele não diagnostica, trata, cura nem previne doenças. As estimativas são informativas e não substituem a orientação de um profissional de saúde ou de educação física. Procure um médico antes de começar a treinar se tiver alguma condição de saúde.

**Imagens** (`docs/loja/`, as mesmas que estão na ficha): ícone 512×512, destaque 1024×500 e 8 telas 1080×1920, com pessoas e dados fictícios. Para gerar de novo: `python3 tools/build_web.py --repo MR-Group-Apps/apps && node tools/play_imagens.js`. O arquivo `9-intervalado` é só da página do projeto. Refazer antes da produção, porque o topo ainda diz "versão beta".

| Arquivo | Texto alternativo |
|---|---|
| destaque-1024x500 | RUN by MR: esporte, treinos e provas, no seu ritmo |
| 1-gravando | Gravação de atividade com distância, tempo, ritmo e botão Pausar |
| 2-inicio | Início com o treino do dia, o botão Começar e o resumo da semana |
| 3-esportes | Escolha do esporte, com corrida, pedal, musculação, natação e outros |
| 4-atividade | Atividade concluída com trajeto, subidas e ritmo |
| 5-forca | Treinos de força com demonstração em 3D |
| 6-juntos | Treino marcado com cinco pessoas em um mapa ilustrado |
| 7-provas | Calendário de provas por mês |
| 8-evolucao | Gráfico de quilômetros por semana |

O e-mail antigo do projeto deve ficar ativo por um tempo, porque versões já instaladas ainda mostram ele.

## 2. Conteúdo do app

| Pergunta | Resposta |
|---|---|
| Acesso ao app | Todas as funções estão disponíveis sem acesso especial. A Turma abre só com um apelido, e quem analisa pode criar o próprio grupo em Início › Turma |
| Anúncios | Não |
| Público-alvo | Só **18 anos ou mais**, e marcar a opção que restringe menores |
| Compras no app | Não, hoje. Mudar quando houver plano PRO (seção 7) |
| Notícias, governo, recursos financeiros | Não |

**Classificação indicativa** (questionário IARC; a redação das perguntas pode variar):

| Assunto | Resposta |
|---|---|
| Categoria | Outros tipos de app. Não é rede social: a Turma é secundária |
| Violência, sexo, drogas, linguagem imprópria | Não há no app |
| Usuários interagem ou trocam conteúdo | **Sim.** Publicações de texto (até 280 letras) e treinos em grupos fechados, incentivos e mensagens prontas. Não há conversa livre, fotos nem vídeos |
| Mostra a localização da pessoa a outros usuários | Não |
| Tem ou promove conteúdo online que não vem no pacote | **Sim**, o calendário de provas; sem violência, sexo, drogas ou linguagem ofensiva |
| Compras digitais, apostas, prêmio em dinheiro, itens sorteados | Não. Pontos e molduras não têm valor nem são sorteados |

Se o formulário perguntar sobre moderação: regras aceitas antes de entrar, denúncia da publicação, bloqueio de pessoa e remoção por quem cuida do grupo. A denúncia de pessoa ainda falta (seção 10).

## 3. Segurança dos dados

Para o Google, coletar é enviar para fora do aparelho. O que fica só no celular não entra: trajeto com mapa, peso, frequência cardíaca, fotos, avatar feito por foto e o desenho do rosto lido nela (o leitor roda dentro do app, em uma versão que não envia dados de uso).

- **Coleta ou compartilha dados?** Sim. **Criptografia em trânsito?** Sim (HTTPS).
- **Criação de conta:** sim, por outro meio: apelido e um código criado pelo app, sem e-mail nem senha.
- **Link para excluir a conta:** https://mr-group-apps.github.io/apps/excluir-conta.html
- **A pessoa pode pedir a exclusão dos dados?** Sim, pelo app e por e-mail.

Em todos: **coletado**, **não compartilhado**, **opcional** e **não temporário**. A Supabase guarda os dados por nossa conta, e o que outras pessoas veem depende de a pessoa entrar e escolher; o Google exclui esses dois casos de "compartilhado".

| Tipo no formulário | O que é no app | Finalidade |
|---|---|---|
| Localização aproximada | Ponto de partida arredondado para cerca de 2 km, para o clima; cidade escrita na temporada | Funcionalidade do app |
| Nome | Apelido na Turma | Funcionalidade, gerenciamento da conta |
| IDs de usuário | Identificador da conta da Turma | Funcionalidade, gerenciamento da conta |
| E-mail e número de telefone | Contato opcional em "Problema ou sugestão" | Comunicações do desenvolvedor |
| Outras informações pessoais | Faixa da temporada (feminina ou masculina) | Funcionalidade do app |
| Informações de condicionamento físico | Esporte, distância, tempo, ritmo, dias ativos, desenho do trajeto sem coordenadas e resultados | Funcionalidade do app |
| Outras mensagens no app | Mensagens prontas do duelo e do treino marcado | Funcionalidade do app |
| Outro conteúdo gerado pelo usuário | Publicações, avatar, nomes de grupos e treinos, texto das sugestões | Funcionalidade do app |
| Outras ações | Incentivos, denúncias e bloqueios | Funcionalidade; prevenção de fraude, segurança e conformidade |
| Diagnóstico | Versão do app e do Android e modelo do celular, se a pessoa deixar marcado na sugestão | Funcionalidade do app |

**Não marcar:** localização precisa, informações de saúde, fotos, vídeos, contatos, histórico da web, IDs do dispositivo.

O Google chama de aproximada a localização em uma área de 3 km² ou mais. Por isso o app arredonda o ponto para cerca de 2 km antes de enviar. O MET Norway recebe esse ponto só depois de a pessoa ativar o clima.

**Conferir** esta tabela com a política sempre que a Turma mudar.

**Beta.92 (31/12/2026): a tabela não muda.** Nenhuma permissão nova no Android. O rosto lido da foto, o vídeo do avatar, a etiqueta da cidade e os lembretes das provas são feitos no celular, e nada disso vai para o servidor. As fotos dos lugares só são baixadas. A política foi ajustada (foto do avatar, etiqueta e fotos dos lugares), com novo aceite. O "ao vivo na prova" está no código, desligado e fora da política e da página do app: ligar muda esta tabela, a ficha e a classificação (`AO_VIVO.md`).

## 4. Declaração de apps de saúde

- **Categoria:** Saúde e condicionamento físico › Atividade e condicionamento físico (*Activity and Fitness*) **e** Nutrição e controle de peso, porque o app registra peso, meta de peso e balança. Não marcar nada em "Medical" nem pesquisa com pessoas.
- **Health Connect**, somente leitura:

| Permissão | Justificativa |
|---|---|
| READ_EXERCISE | Trazer para o histórico os treinos feitos no relógio, com tipo, data e duração, quando a pessoa toca em Conectar relógio. |
| READ_DISTANCE | Mostrar a distância desses treinos e somá-la à meta e à evolução semanal. |
| READ_HEART_RATE | Mostrar a frequência cardíaca média e máxima de cada treino importado. |

Os dados são lidos com o app aberto e não são vendidos nem usados em anúncios. Batimentos nunca saem do aparelho. **Só dizer que "nada é enviado" depois de resolver o item 2 da seção 10.**

## 5. Localização

- **Serviço em primeiro plano, tipo localização:** "A pessoa toca em Gravar e inicia uma corrida, caminhada ou pedalada. O app registra o trajeto, a distância e o ritmo, inclusive com a tela apagada. Uma notificação fica visível o tempo todo, com o botão Pausar. O serviço termina quando a pessoa conclui ou descarta a atividade. Se ele fosse interrompido ou adiado, o trajeto ficaria incompleto."
- **Localização precisa:** "Medir trajeto, distância e ritmo de um treino em tempo real exige pontos com precisão de poucos metros. A localização aproximada não permite calcular esses valores. A permissão é pedida quando a pessoa inicia o recurso."
- **Localização em segundo plano:** o app não pede `ACCESS_BACKGROUND_LOCATION`. Se o Google pedir a declaração mesmo assim, usar o texto do serviço em primeiro plano.
- **Bluetooth:** só para cinta cardíaca e balança, com `neverForLocation`.

**Roteiro do vídeo (até 1 minuto):**
1. Abrir o RUN by MR e tocar em Gravar.
2. Escolher Corrida, começar e permitir a localização.
3. Mostrar a distância andando na tela e a notificação da gravação.
4. Apagar a tela, andar um pouco e acender de novo.
5. Mostrar que a distância aumentou, segurar o botão de concluir e mostrar que a notificação sumiu.

## 6. Chave de assinatura

O Android só atualiza por cima, mantendo os dados, se o pacote (`ia.mrgroup.run`) e o certificado forem os mesmos e a versão não for menor. Por isso, a chave da Play precisa ser a mesma das betas.

- Certificado das betas, SHA-256 (informação pública, lida do `run-by-mr.apk` da beta.89): `64:D6:14:06:8A:B8:BC:0B:11:9B:57:F5:30:94:56:C8:88:A0:6A:49:9E:0A:85:5D:91:79:03:AF:F0:D9:BC:37`
- A chave é RSA de 4096 bits. O Google pede 2048 ou mais.

**Passo a passo (titular, no computador que tem a pasta `Documentos\Chave RUN by MR`).** Os nomes entre aspas são os da Play Console em português de Portugal vistos em 28/12/2026; os demais podem mudar um pouco.
1. Copiar a pasta da chave para um pen drive. Ela tem a chave (`run-by-mr.p12`) e a senha.
2. Instalar o Java, no PowerShell: `winget install EclipseAdoptium.Temurin.21.JRE`. Fechar e abrir o PowerShell de novo.
3. Ver o nome da chave: `keytool -list -keystore "$([Environment]::GetFolderPath('MyDocuments'))\Chave RUN by MR\run-by-mr.p12"`. Ele pede a senha; o nome é o texto antes da primeira vírgula. A impressão SHA-256 mostrada deve ser a de cima.
4. Na Play Console: "Painel de controlo" › "Testes internos" › "Crie um novo lançamento". **Antes de enviar o arquivo**, na parte de integridade ou assinatura da app, tocar na opção de alterar a chave de assinatura.
5. Escolher fornecer a própria chave, a partir de um keystore Java, e seguir a tela. Ela entrega o programa PEPK, uma chave pública do Google e o comando. No comando, trocar só o caminho do arquivo e o nome da chave. Ele cria um arquivo cifrado, que vai só para a Play Console: nunca por mensagem, e-mail ou GitHub. O PEPK não foi testado aqui; o Java abre a chave em `.p12` pelo modo que keystores Java usam.
6. Conferir se o SHA-256 do **certificado da chave de assinatura da app** é igual ao de cima. O certificado da chave de envio pode ser o mesmo. Se o primeiro for diferente, **parar** e não liberar para ninguém.
7. Enviar o `mr-saude-VERSÃO.aab` (por exemplo, `mr-saude-1.0.0-beta.92.aab`). Ele está dentro do `mr-aab-play-store.zip`, em Artifacts, no fim da página da execução da etiqueta no GitHub (os outros nove arquivos não são usados). Abrir a execução da etiqueta que vai ser enviada, na [lista de execuções](https://github.com/MR-Group-Apps/apps/actions/workflows/android.yml), e conferir se a versão no nome do arquivo é a mesma. Até a beta.91, o arquivo se chamava só `mr-saude.aab`, igual em todas as versões: não reaproveitar um que já esteja em Downloads.
8. Em um celular com a versão do site e backup feito, instalar pela Play por cima e conferir os registros. Só depois convidar outras pessoas.

A "proteção automática", que confere o instalador, fica desativada: o mesmo app também é distribuído pelo site.

A chave só pode ser trocada antes do teste aberto ou da produção. Quem já tiver instalado pelo teste interno precisa reinstalar se ela mudar. Os apps novos entram por padrão em uma assinatura criada pelo Google, que não serve aqui.

**Regra das versões:** o arquivo da loja e o APK do site devem sair da mesma execução do GitHub, com o mesmo número. Se a loja ficar atrás do site, quem usa o site não consegue passar para ela.

O Google recomenda que a chave de envio seja diferente da chave do app. Hoje o GitHub usa a mesma. Dá para começar assim e criar a chave de envio separada depois.

## 7. Plano PRO no futuro

- Assinatura de recursos digitais dentro do app, em regra, precisa usar o sistema de cobrança do Google Play. Um link do app para pagar em outro lugar só é aceito nas exceções da política.
- Com cobrança, a conta pessoal passa a mostrar o endereço completo na loja. É um motivo para pensar em conta de organização.
- Na publicação do PRO, rever: Compras no app, Segurança dos dados, política de privacidade e descrição.

## 8. O que o arquivo da loja tem de diferente

O `mr-saude-VERSÃO.aab` sai do CI no artefato `mr-aab-play-store`, com `-Ploja`:
- não tem a permissão nem o código de baixar e instalar atualização (`app/src/direto` fica de fora e entra `app/src/loja`); o CI reprova se aparecer;
- não mostra a parte de atualização no menu;
- o convite leva à página da Play Store, só com o RUN by MR.

Antes da produção, trocar o nome da versão de `1.0.0-beta.N` para `1.0.0` e rever o aviso de versão beta na política de privacidade.

## 9. Teste fechado (conta pessoal)

Pelo menos 12 pessoas por 14 dias seguidos; convidar 15. Elas entram pelo link do teste e instalam pela Play. Guardar os comentários, porque o Google pergunta sobre o teste no pedido de produção.

## 10. O que resolver antes da análise

O teste interno (até 100 pessoas) pode começar antes. Resolver antes do teste fechado:

1. **Denunciar e bloquear pessoas em toda a Turma: feito no código, falta publicar.** Grupo, dupla, duelo, treino marcado e ranking têm denúncia da pessoa e bloqueio. O arquivo do servidor vem antes do app.
2. **Treinos do relógio na Turma: feito no código, falta publicar.** O que vem do Health Connect não conta nos dias da semana nem da dupla e não pode ser publicado. A política foi ajustada, com novo aceite.
3. **Página de exclusão de conta no ar.** Ela vai para o site com a próxima versão publicada. Abrir o link antes de colar no formulário.
4. **Textos de versão de teste.** Trocar "versão beta" no topo e rever o fim da política, que recomenda revisão jurídica antes da loja.

Riscos que não dependem do código: o Google pode entender que o app exige conta de organização, porque a regra cita "apps de saúde" sem dizer se condicionamento físico entra; e a conta pessoal mostra o nome legal do titular na loja.

A partir de janeiro de 2027, o Google passa a informar a faixa de idade no Brasil (ECA Digital). Como o app é só para adultos, o caminho é marcar 18+ e restringir menores; conferir com o advogado se basta.

## Fontes
- Conteúdo de usuários: https://support.google.com/googleplay/android-developer/answer/9876937
- Exclusão de conta: https://support.google.com/googleplay/android-developer/answer/13327111
- Público-alvo e restrição de menores: https://support.google.com/googleplay/android-developer/answer/9867159
- Brasil e ECA Digital: https://support.google.com/googleplay/android-developer/answer/6223646 e https://developer.android.com/distribute/age-appropriate-experiences/regional-protections
- Tipo de conta: https://support.google.com/googleplay/android-developer/answer/13634885
- Imagens e textos: https://support.google.com/googleplay/android-developer/answer/9866151 e https://support.google.com/googleplay/android-developer/answer/9859152
- Segurança dos dados: https://support.google.com/googleplay/android-developer/answer/10787469
- Categorias de saúde: https://support.google.com/googleplay/android-developer/answer/14738291
- Permissões de saúde: https://support.google.com/googleplay/android-developer/answer/12991134
- Serviço em primeiro plano: https://support.google.com/googleplay/android-developer/answer/13392821
- Localização em segundo plano: https://support.google.com/googleplay/android-developer/answer/9799150
- Localização precisa: https://support.google.com/googleplay/android-developer/answer/17033915
- Assinatura: https://support.google.com/googleplay/android-developer/answer/9842756 e https://developer.android.com/google/play/app-updates
- Atualização própria proibida: https://support.google.com/googleplay/android-developer/answer/16559646
- Cobrança: https://support.google.com/googleplay/android-developer/answer/10281818
- Teste de contas pessoais: https://support.google.com/googleplay/android-developer/answer/14151465
- Android 16: https://developer.android.com/about/versions/16/behavior-changes-16
