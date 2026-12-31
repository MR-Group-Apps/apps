# Ao vivo na prova (ciclo 670)

Quem corre cria um link e manda pelo WhatsApp. Quem recebe abre no navegador, sem instalar nada, e vê o ponto no percurso da prova, os km feitos, quanto falta, a maior subida e a hora prevista de chegada. Pedido de 31/12/2026.

**Situação: desligado.** Não há `"aovivo"` em `mr.config.json`. Sem ele, o botão não aparece no app, a página não vai para o site e a política não muda.

## Como funciona
- **Onde:** cartão da prova no Início, na véspera e no dia › **Correr ao vivo**. A tela explica o que sai e pede a autorização, uma vez por prova.
- **Quando envia:** de "Começar a prova" até a distância da prova, a cada 15 s (60 s em pausa), também com a tela apagada, pelo mesmo caminho do duelo. Para antes se a pessoa conclui, descarta ou toca em "Parar o ao vivo". Treino comum nunca envia.
- **Sem sinal:** a página mostra o último ponto e há quanto tempo ele foi visto. Pontos atrasados não são reenviados.
- **Chegada prevista:** pela estratégia salva; sem meta, pelo ritmo até ali, depois do primeiro km.
- **Prova sem percurso:** aparecem os km e o botão do Google Maps, sem desenho. Não há mapa de ruas na página.

## Privacidade
- Tudo sai cifrado (AES-GCM, chave de 128 bits). A chave fica só no link, depois do `#`, que o navegador não envia a ninguém. O banco não consegue ler nome, prova nem lugar.
- O banco guarda só o último envio, sem ligação com a Turma, com o endereço e o segredo em sha256. Só o celular de quem corre tem o segredo para enviar ou apagar.
- Na chegada, o ponto é trocado por distância e tempo, disponíveis por 2 horas. Desligar apaga na hora. Sem envio por 3 horas, ou 36 horas depois de criado, o link para de valer; a linha, ainda cifrada, é apagada no uso seguinte.
- Quem tem o link vê, e pode repassar. A tela avisa.

## Limites
- Até 2.000 links ao mesmo tempo e o tráfego do plano gratuito (5 GB por mês, dividido com a Turma).
- As funções não pedem conta, como a de "Problema ou sugestão": alguém mal-intencionado poderia ocupar os 2.000 lugares, sem ver nada de ninguém.
- Falta testar em um celular, com a tela apagada, em uma corrida de verdade.

## Para ligar (com o ok do titular)
1. Rodar no Supabase o que mudou em `servidor/turma.sql` (`TURMA.md`, "Mudar o servidor pelo celular"). O servidor vem antes do app.
2. Pôr `"aovivo": true` dentro de `turma` e mudar `policyVersion`, em `mr.config.json`, para o app pedir novo aceite.
3. Rever a ficha e as respostas da Play Store:
   - Descrição: "Peso, batimentos e localização não vão para esse servidor" e "Os outros veem a sua distância, nunca o lugar" passam a ter a exceção do ao vivo.
   - Classificação: "Mostra a localização da pessoa a outros usuários" passa a **Sim**. Pode mudar a faixa etária.
   - Segurança dos dados: o Google [dispensa declarar](https://support.google.com/googleplay/android-developer/answer/10787469) o que vai cifrado de ponta a ponta, se nem o desenvolvedor consegue ler. É o caso, mas conferir antes de enviar.
   - Serviço em primeiro plano: citar o ao vivo no texto da declaração.
4. Incluir em `NOV234.L` e publicar a versão.

Testes: `python3 tests/test_turma.py aovivo` (precisa do PostgreSQL; não roda no GitHub).
