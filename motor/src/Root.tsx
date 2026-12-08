import { Composition } from "remotion";
import { VersiculoOverlay, VersiculoProps } from "./VersiculoOverlay";
import { CartaoLateral, CartaoProps } from "./CartaoLateral";

// Camadas transparentes que a edição sobrepõe à aula: pergaminho de versículo (faixa de baixo)
// e cartão lateral (pergaminho à direita). A duração vem das props.

const versiculo: VersiculoProps = {
  texto: "No princípio criou Deus os céus e a terra.",
  referencia: "Gênesis 1:1",
  duracao: 8,
};

const cartao: CartaoProps = {
  ini: 0,
  fim: 10,
  titulo: "NÃO É DEUS",
  itens: [
    { texto: "O Sol", icone: "sol", t: 1, risca: 2 },
    { texto: "A Lua", icone: "lua", t: 3, risca: 4 },
  ],
  final: { texto: "UM ÚNICO DEUS", sub: "criador de todas as coisas", t: 6, ts: 7 },
};

export const RemotionRoot = () => (
  <>
    <Composition
      id="Versiculo"
      component={VersiculoOverlay}
      durationInFrames={240}
      fps={30}
      width={1920}
      height={1080}
      defaultProps={versiculo}
      calculateMetadata={({ props }) => ({ durationInFrames: Math.round(props.duracao * 30) })}
    />
    <Composition
      id="Cartao"
      component={CartaoLateral}
      durationInFrames={300}
      fps={30}
      width={1920}
      height={1080}
      defaultProps={cartao}
      calculateMetadata={({ props }) => ({ durationInFrames: Math.round((props.fim - props.ini) * 30) })}
    />
  </>
);
