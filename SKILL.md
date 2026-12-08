---
name: edicao-360
description: Edita as aulas da série Jornada Bíblica 365 (Pastor Michel Simplício) gravadas em vídeo. Junta os arquivos, corta a preparação e as interrupções, põe a vinheta de abertura e a de encerramento, escreve na tela os versículos citados (ACF) num pergaminho, acrescenta cartões animados na lateral e zooms no rosto. Antes de editar, entrega a lista de cortes, versículos e cartões para aprovação. Use quando pedirem para editar, montar ou finalizar uma aula da Jornada Bíblica 365, ou chamarem /edicao-360.
argument-hint: "[vídeo1] [vídeo2 ...]"
---

# Edição 360: aula da Jornada Bíblica 365

Fale em português simples com quem pediu. A edição segue sempre esta ordem, e só renderiza depois da aprovação da lista.

## 0. Saudação (sempre, antes de qualquer outra coisa)

A primeira coisa que você escreve, antes de rodar qualquer comando, é exatamente:

> Olá, a paz de Cristo! Vamos começar a editar mais um vídeo abençoado. 🙏

Logo em seguida, confira se há versão nova: `bash "<skill>/scripts/atualizacao.sh"`.
- **EM_DIA:** diga numa linha curta "Edição 360 versão X, atualizada." e siga.
- **NOVA:** mostre a versão nova e a lista do que mudou, e pergunte se quer atualizar antes de começar. Com o "sim", rode `bash "<skill>/scripts/atualizacao.sh" --aplicar`. Uma versão nova pode trazer instruções novas: depois de atualizar, leia este arquivo de novo antes de seguir. Com o "não", siga na versão atual.
- **SEM_ACESSO:** siga normalmente; só avise numa linha que não deu para conferir atualizações (sem internet ou sem permissão no repositório).
- **ALTERADA:** não force nada; avise que os arquivos da skill foram mudados neste computador e siga na versão atual.

Depois disso siga para o passo 1.

`<skill>` é a pasta deste arquivo. `PY` é `~/.edicao-360/venv/bin/python` e `ED` é `PY <skill>/scripts/edicao.py`.

## 1. Conferir o computador (sempre, antes de tudo)

Rode `bash "<skill>/scripts/verificar.sh"` e repasse o resultado em poucas linhas.

- **Saída 0 (PRONTO):** siga.
- **Saída 2 (falta o Homebrew):** o instalador do Homebrew pede a senha do Mac, e você nunca digita senha. Explique isso e peça que a pessoa rode no Terminal o comando que o verificador mostrou. Se existir a ferramenta de terminal do app (`run_in_terminal`), ofereça abrir o comando lá para ela digitar a senha. Quando ela disser que terminou, rode o verificador de novo.
- **Saída 1 (falta algo):** mostre a lista do que falta e pergunte se pode instalar. Avise que na primeira vez leva de 10 a 20 minutos e baixa cerca de 1,5 GB. Só com o "sim" dela rode `bash "<skill>/scripts/verificar.sh" --instalar` em segundo plano. Depois confira de novo, sem a opção `--instalar`.

Nunca use `sudo` e não instale nada fora do que o verificador faz.

## 2. Receber os vídeos

Os vídeos vêm no pedido ou como caminhos na conversa.
- **Ordem:** com mais de um arquivo, use a ordem dos nomes (`-001`, `-002`, "final"…). Na dúvida, pergunte.
- **Pasta de trabalho:** crie `TRAB = <pasta dos vídeos>/edicao-360-<nome>` (ex.: `edicao-360-aula2`). Nada é gravado em cima dos vídeos originais.
- **Nome da saída:** o campo `"nome"` do plano (ex.: `"aula2-jornada-365"`).

## 3. Transcrever

Rode `ED transcrever TRAB <vídeo1> [vídeo2 ...]` em segundo plano. Leva cerca de 1/4 da duração no Mac com chip Apple.

O resultado fica em `TRAB/transcricao/NN.txt`, nos tempos de origem de cada arquivo, e em `videos.json`.

## 4. Montar a análise (sem renderizar nada)

Leia as transcrições inteiras.

**Cortes.** Escreva `TRAB/plano.json` com a lista `videos` (`arquivo` com caminho absoluto, `ini`, `fim` em segundos de origem) e um texto curto em `notas_cortes`.
- **Começo:** corte a preparação ("está gravando?", "beleza", silêncio). A aula começa na primeira frase real ("Seja muito bem-vindo…").
- **Fim:** termina logo depois da despedida ("Deus te abençoe. Até lá."). Corte o que vem depois: conversa com outra pessoa, "deixa eu pausar a câmera".
- **Emenda entre arquivos:** confira se o segundo arquivo não repete a última fala do primeiro e se a junção faz sentido. Corte a conversa paralela ou a interrupção que ficar entre eles.
- **Conferência visual:** veja os pontos de corte com `ED quadros TRAB <vídeo> t1 t2 …` e olhe a folha.
- **Pausas internas:** pausas curtas ficam. Só corte trecho que não faz parte da aula.

Depois rode `ED aula TRAB`. Ele gera:
- `transcricao/aula.txt`, nos tempos da aula montada, com o tempo final entre parênteses;
- `aula-palavras.txt`, palavra a palavra.

**Daqui em diante, todo tempo que você escrever no plano é tempo da aula montada.**

**Versículos** (`versos`: `ini`, `fim`, `ref`, `texto`):
- **Quando entra:** um por versículo que ele cita ou lê. Entra quando ele começa a ler (ou diz a referência) e sai 1 a 2 s depois de terminar; no mínimo 8 s na tela.
- **Texto:** sempre da Almeida Corrigida Fiel (ACF), buscado na hora em `https://www.bibliaonline.com.br/acf/<livro>/<capítulo>/<versículo>` (ex.: `/acf/gn/1/26`). Nunca escreva de memória.
  - Se ele lê só uma parte, use o versículo inteiro, ou corte no fim de uma oração com "…".
  - Se a busca falhar, escreva o texto que achar e marque "(conferir)" na referência da tabela.
- **Formato da referência:** "Gênesis 1:26".

**Cartões laterais** (`cartoes`): siga `<skill>/referencias/cartoes.md`. Um plano completo de exemplo está em `<skill>/referencias/plano-exemplo.json`.
- **Onde entram:** onde a fala lista, define uma palavra, contrasta ou encadeia ideias.
- **Quantos:** mais ou menos um por minuto de aula. Nunca junto com um versículo.
- **Sincronia:** cada item entra na palavra exata, tirada de `aula-palavras.txt`.
- **Campo `fala`:** guarde a frase dele que justifica o cartão.

**Rosto.** Veja um quadro do vídeo e ajuste `rosto` com o centro do rosto em fração da largura e da altura. O padrão `[0.495, 0.38]` serve para o enquadramento do escritório do Pastor Michel.

## 5. Aprovação (parada obrigatória)

Rode `ED tabela TRAB` e mostre o conteúdo de `TRAB/tabela.md` na conversa: cortes, todos os versículos com o texto e todos os cartões. Pergunte o que aprova, o que tira e o que muda.

Ajuste o `plano.json` e mostre a tabela de novo até ouvir a aprovação. Sem aprovação, não renderize nada.

## 6. Editar

Antes de renderizar, confira o espaço livre: `df -h ~`. Se houver menos de 8 GB, avise e pare.

1. `ED zooms TRAB`: zooms 1.0 / 1.25 / 1.5 no começo das frases. Ficam abertos nos versículos e vão no máximo até 1.25 durante os cartões.
2. `ED camadas TRAB`, em segundo plano: renderiza os pergaminhos e os cartões, de 30 s a 1 min cada. Só refaz o que mudou.
3. **Teste:** `ED montar TRAB <ini> <fim>`, com uns 60 s da aula que tenham um versículo e um cartão. Mostre à pessoa antes da versão inteira.
4. **Final:** `ED montar TRAB`, em segundo plano. A saída é `TRAB/saida/<nome>-vN.mp4`, com abertura, aula e encerramento. Nunca sobrescreve um arquivo: cada versão ganha um número novo.

## 7. Conferir e entregar

- **Quadros:** confira com `ED quadros TRAB <saída> …` nos pontos de corte, em 2 ou 3 versículos e em 2 ou 3 cartões (os tempos da tabela já são os do vídeo final).
  - O pergaminho não pode cobrir a boca.
  - O cartão não pode encostar no rosto.
- **Arquivo:** confira a duração e se o vídeo é 1920x1080 a 29,97 fps, com `ffprobe`.
- **Entrega:** diga onde está o arquivo, quanto dura e o que foi feito. Ofereça ajustes; um ajuste é mudar o `plano.json` e repetir o passo 6.

## Atualizar

Se pedirem para atualizar a Edição 360, rode `bash "<skill>/scripts/atualizacao.sh" --aplicar` e depois `bash "<skill>/scripts/verificar.sh"` (uma versão nova pode precisar de bibliotecas novas). Se o repositório estiver privado e este computador não tiver permissão de leitura nele, a atualização responde SEM_ACESSO; nesse caso, explique que quem distribui a skill precisa liberar o acesso (usuário do GitHub ou chave de acesso do computador).

## Regras

- **ACF sempre conferida na internet.** Um versículo errado na tela é o pior erro desta edição.
- **Nada cobre a boca nem o rosto:** os versículos ficam na faixa de baixo e os cartões na lateral direita.
- **Sem render antes da aprovação da tabela.**
- **Os vídeos originais nunca são alterados.**
