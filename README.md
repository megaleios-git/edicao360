<div align="center">

# 📜 Edição 360

**A gravação da aula entra crua e sai editada como episódio da Jornada Bíblica 365.**

Vinheta de abertura · cortes limpos · versículos na tela (ACF) · cartões animados na lateral · zooms no rosto · encerramento

![Camadas da Edição 360](referencias/demo.jpg)

</div>

---

## O que ela faz

Você entrega um ou mais arquivos de vídeo da aula. A skill faz o resto, em duas paradas:

```
 vídeos crus ──► confere o computador ──► transcreve ──► analisa ──► 📋 LISTA PARA APROVAR
                                                                            │
 🎬 vídeo final ◄── confere os quadros ◄── monta ◄── renderiza animações ◄──┘ (depois do seu "ok")
```

1. **Confere o computador.** Vê se o necessário está instalado e, com a sua autorização, instala o que falta.
2. **Junta e corta.** Une os arquivos na ordem e corta a preparação do começo ("tá gravando?"), o que vem depois da despedida e as interrupções no meio.
3. **Acha os versículos.** Cada vez que o professor cita ou lê um versículo, o texto entra na tela na versão **Almeida Corrigida Fiel**, conferido na internet. Ele aparece num pergaminho que se abre na faixa de baixo, sem cobrir o rosto.
4. **Sugere cartões laterais.** Onde a fala lista, define, contrasta ou encadeia ideias, um pergaminho entra pela direita e vai sendo escrito junto com a fala, palavra por palavra.
5. **Mostra tudo numa tabela** (cortes, versículos com o texto, cartões) e **espera a sua aprovação**.
6. **Edita.** Abertura, aula com zooms no rosto (aberto nos versículos), pergaminhos, cartões, áudio normalizado e encerramento.
7. **Confere** os quadros dos pontos importantes e entrega o MP4 em 1920×1080.

## Como usar

Depois de instalada, chame a skill com os vídeos:

```
/edicao-360 ~/Videos/Aula 2-001.MP4 ~/Videos/Aula 2 final-002.MP4
```

Ou peça com as suas palavras: *"edita a aula 2 da Jornada Bíblica, os vídeos estão na pasta Aula 2"*.

Ela sempre começa com uma saudação:

> Olá, a paz de Cristo! Vamos começar a editar mais um vídeo abençoado. 🙏

Tudo o que ela gera fica numa pasta nova ao lado dos vídeos (`edicao-360-aula2/`). Os arquivos originais nunca são alterados.

### Exemplo da tabela de aprovação

| # | Tempo | Referência | Texto (ACF) |
|---|---|---|---|
| 1 | 01:54 | Gênesis 1:1 | No princípio criou Deus os céus e a terra. |
| 2 | 03:28 | Colossenses 1:17 | E ele é antes de todas as coisas, e todas as coisas subsistem por ele. |

| # | Tempo | Quando ele diz | O que entra na lateral |
|---|---|---|---|
| 1 | 02:51 | "esse copo existe porque alguém fez… Deus é" | **EXISTE PORQUE ALGUÉM FEZ**: O copo · A Bíblia · A mesa → **DEUS É** |
| 2 | 03:49 | "poli são vários, teísmo deuses" | **POLITEÍSMO**: POLI = vários · TEÍSMO = deuses → **VÁRIOS DEUSES** |

Você aprova, tira ou muda o que quiser, e só então a edição começa.

## Instalação

> 🔒 **Repositório privado.** Para instalar é preciso ter acesso liberado por quem distribui a skill, de uma destas formas:
> - **Usuário do GitHub:** você recebe um convite com acesso de leitura e faz login uma vez no computador (`gh auth login`).
> - **Chave de acesso do computador** (sem conta no GitHub): o agente gera uma chave no seu Mac (`ssh-keygen -t ed25519 -f ~/.ssh/edicao360`) e você envia a parte pública (`~/.ssh/edicao360.pub`) para quem distribui. Ela é cadastrada como *deploy key*, só de leitura, e a instalação usa o endereço `git@github.com:megaleios-git/edicao360.git`.

**Pelo seu agente de IA** (o que roda skills no seu computador), peça:

> Instala a skill de https://github.com/megaleios-git/edicao360

**Ou à mão**, clonando na pasta de skills do seu agente, com o nome `edicao-360`:

```bash
git clone https://github.com/megaleios-git/edicao360.git <pasta-de-skills>/edicao-360
```

No primeiro uso a skill confere o computador e pede autorização para instalar o que faltar.

| O que | Para quê | Como é instalado |
|---|---|---|
| Homebrew | instalador de programas do Mac | você roda o comando que a skill mostrar (ele pede a senha do Mac) |
| ffmpeg | corta, junta, aplica os zooms e exporta | `brew install ffmpeg` |
| Node.js 18+ | motor das animações | `brew install node` |
| Python 3.9+ | reconhecimento de voz | já vem no Mac, ou `brew install python@3.12` |
| faster-whisper + modelo "small" | transcrição palavra a palavra | num ambiente próprio em `~/.edicao-360` |
| Remotion + navegador do render | desenha os pergaminhos e cartões | `npm install` na pasta `motor/` |

Na primeira vez leva de 10 a 20 minutos e baixa cerca de 1,5 GB. Nada é instalado sem a sua autorização, e nada usa `sudo`.

Para conferir à mão a qualquer momento:

```bash
bash scripts/verificar.sh             # só confere
bash scripts/verificar.sh --instalar  # instala o que falta (menos o Homebrew)
```

### Requisitos

- Mac (chip Apple ou Intel) com macOS recente
- Internet (para instalar, buscar o texto da ACF e carregar as fontes)
- Uns 8 GB livres para editar uma aula de 25 minutos

## Atualizações

A cada edição, logo depois da saudação, a skill confere se existe versão nova e mostra o que mudou:

> Há uma versão nova da Edição 360 (1.2.0, você tem a 1.1.0). O que mudou: …
> Quer atualizar antes de começar?

Se você disser que sim, ela baixa a versão nova e segue. Para atualizar a qualquer momento, peça *"atualiza a edição 360"* ou rode:

```bash
bash scripts/atualizacao.sh --aplicar
```

A versão instalada está no arquivo `VERSAO`. Se o acesso ao repositório for retirado, a cópia instalada continua funcionando, mas deixa de receber versões novas.

## Por dentro

```
edicao-360/
├── SKILL.md              o passo a passo que o agente segue
├── scripts/
│   ├── verificar.sh      confere e instala as dependências
│   ├── atualizacao.sh    confere e aplica versões novas
│   └── edicao.py         transcrever · aula · zooms · tabela · camadas · montar · quadros
├── motor/                projeto Remotion: pergaminho de versículo e cartão lateral
├── vinhetas/             abertura (7,5 s) e encerramento (20 s) da série
└── referencias/          como escrever os cartões
```

O coração da edição é um `plano.json` por aula: cortes, versículos, cartões, zooms e a posição do rosto. Para ajustar alguma coisa depois, basta mudar o plano e montar de novo. Só as animações que mudaram são refeitas, e cada versão sai com um número novo (`-v1`, `-v2`…), sem apagar a anterior.

As animações saem em WebM com transparência (poucos KB cada) e entram por cima da aula no ffmpeg. O vídeo final é exportado em H.264 com aceleração do Mac (VideoToolbox), com o áudio da aula normalizado em −16 LUFS.

---

<div align="center">

**Jornada Bíblica 365** · com Pastor Michel Simplício
*Um ano. Uma Palavra. Uma caminhada.*

</div>
