# Cartões laterais

O cartão é um pergaminho vertical que entra pela direita, sobre a parede e a cortina, se desenrola e vai sendo escrito junto com a fala. Ele termina com uma conclusão em destaque. Serve para mostrar na tela o que o professor está explicando.

## Onde vale um cartão

| A fala… | Cartão |
|---|---|
| lista coisas ("consciência moral, raciocinar, amar…") | título + itens entrando um a um |
| explica uma palavra ("poli são vários, teísmo deuses") | itens sem ícone: `POLI` com sub `= vários` |
| nega uma série ("o Sol não é Deus, a Lua não é Deus…") | itens com ícone, cada um riscado (`risca`), e no fim a conclusão |
| contrasta ("existe porque alguém fez… Deus é") | itens + conclusão com `pre` ("mas") |
| encadeia passos ("questiona, distorce, contradiz") | itens na ordem, com a conclusão opcional |
| resume a aula ("em três capítulos encontramos…") | lista com os temas |

Não vale cartão para:
- frase solta;
- opinião ou piada;
- trecho com versículo na tela (deixe pelo menos 2 s de folga antes e depois);
- trecho que repete um cartão anterior.

Use mais ou menos um cartão por minuto de aula, no máximo.

## Formato (dentro de `cartoes` no plano.json)

Todos os tempos são em segundos da aula montada. Pegue cada tempo da palavra exata em `transcricao/aula-palavras.txt`.

```json
{
  "fala": "o Sol não é Deus, a Lua não é Deus, não existe o deus do mar…",
  "ini": 240.9,
  "fim": 252.7,
  "titulo": "NÃO É DEUS",
  "tt": 241.2,
  "itens": [
    {"texto": "O Sol", "icone": "sol", "t": 241.35, "risca": 241.8},
    {"texto": "A Lua", "icone": "lua", "t": 242.85, "risca": 243.25},
    {"texto": "Deus do mar", "icone": "mar", "t": 245.3, "risca": 246.0},
    {"texto": "Deus da terra", "icone": "terra", "t": 246.55, "risca": 247.05}
  ],
  "final": {"texto": "UM ÚNICO DEUS", "sub": "criador de todas as coisas", "t": 248.65, "ts": 250.7}
}
```

| Campo | O que é |
|---|---|
| `fala` | A frase dele que justifica o cartão. Só aparece na tabela de aprovação. |
| `ini` / `fim` | Quando o cartão entra e sai. `ini` fica ~0,3 s antes do primeiro elemento e `fim` ~1 s depois do último. Na tela, entre 8 e 35 s. |
| `titulo` | Em MAIÚSCULAS, até ~24 letras. Não é obrigatório coincidir com uma palavra dita. |
| `tt` | Quando o título é escrito. Sem `tt`, ele entra junto com o cartão. |
| `itens[].texto` | Até ~16 letras com ícone, até ~8 sem ícone (fica grande). No máximo 4 itens. |
| `itens[].t` | Quando a linha entra: a palavra correspondente. |
| `itens[].sub` / `ts` | Complemento em itálico ("alguém fez", "= vários") e quando ele aparece. |
| `itens[].risca` | Quando a linha é riscada de vermelho. |
| `itens[].icone` | `copo`, `biblia`, `mesa`, `sol`, `lua`, `mar`, `terra`. Ou nenhum: num cartão, ou todos os itens têm ícone, ou nenhum tem. |
| `final` | A conclusão em destaque, opcional: `pre` (linha pequena antes), `texto` (até 8 letras fica enorme; até ~14 fica médio), `sub`, `t`, `ts`. |

Precisa de um ícone novo? Ele é um traço SVG em `motor/src/CartaoLateral.tsx` (objeto `ICONES`, desenho 64×64 em linha). Se o ícone não fizer falta de verdade, use o cartão sem ícones.

## Conferir antes de mostrar a tabela

- Nenhum cartão se sobrepõe a outro cartão nem a um versículo.
- Cada tempo cai na palavra certa: confira em `aula-palavras.txt`.
- O texto é curto e diz o que ele diz, sem acrescentar doutrina que não está na fala.
