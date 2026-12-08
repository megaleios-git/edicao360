import React from "react";
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { INK, cinzel, clamp, fell } from "./estilo";

// Camada transparente: pergaminho vertical na lateral direita (parede/cortina), que se desenrola,
// escreve um título e itens sincronizados com a fala e fecha com uma conclusão em destaque.
// Todos os tempos vêm em segundos da aula montada; `ini` é quando o cartão entra.

export type ItemCartao = {
  texto: string;
  t: number; // quando a linha entra
  icone?: "copo" | "biblia" | "mesa" | "sol" | "lua" | "mar" | "terra";
  sub?: string;
  ts?: number; // quando o sub aparece
  risca?: number; // quando a linha é riscada
};

export type CartaoProps = {
  ini: number;
  fim: number;
  titulo: string;
  tt?: number; // quando o título é escrito (padrão: na entrada)
  itens: ItemCartao[];
  final?: { pre?: string; texto: string; sub?: string; t: number; ts?: number };
};

const W = 470;
const DIREITA = 64;
const CENTRO_Y = 470;
const VERMELHO = "#7a1d12";

const ICONES: Record<string, string> = {
  copo: "M18 10 L23 56 L41 56 L46 10 M20 27 Q32 32 44 27",
  biblia: "M32 18 C24 11 13 11 6 15 L6 52 C13 48 24 48 32 54 C40 48 51 48 58 52 L58 15 C51 11 40 11 32 18 Z M32 18 L32 54 M42 24 L42 36 M37 28 L47 28",
  mesa: "M6 24 L58 24 M12 18 L52 18 L58 24 M6 24 L12 18 M11 24 L11 54 M53 24 L53 54 M18 24 L18 44 M46 24 L46 44",
  sol: "M32 20 A12 12 0 1 1 31.9 20 Z M32 4 L32 12 M32 52 L32 60 M4 32 L12 32 M52 32 L60 32 M12 12 L18 18 M46 46 L52 52 M52 12 L46 18 M12 52 L18 46",
  lua: "M40 8 A24 24 0 1 0 56 46 A19 19 0 1 1 40 8 Z",
  mar: "M4 22 Q12 14 20 22 T36 22 T52 22 T60 20 M4 36 Q12 28 20 36 T36 36 T52 36 T60 34 M4 50 Q12 42 20 50 T36 50 T52 50 T60 48",
  terra: "M2 54 L22 24 L32 38 L42 20 L62 54 Z M18 30 L22 24 L27 31",
};

const Icone: React.FC<{ nome: string; p: number }> = ({ nome, p }) => (
  <svg width={60} height={60} viewBox="0 0 64 64" style={{ flexShrink: 0 }}>
    <path
      d={ICONES[nome]}
      pathLength={1}
      fill="none"
      stroke={INK}
      strokeWidth={3.2}
      strokeLinecap="round"
      strokeLinejoin="round"
      strokeDasharray={1}
      strokeDashoffset={1 - p}
    />
  </svg>
);

const Vara: React.FC<{ top: number }> = ({ top }) => (
  <div style={{ position: "absolute", left: -18, top, width: W + 36, height: 30 }}>
    <div
      style={{
        position: "absolute",
        left: 12,
        right: 12,
        top: 4,
        height: 22,
        borderRadius: 11,
        background: "linear-gradient(180deg,#3b200c 0%,#8a5428 35%,#c88d4f 50%,#7a4720 70%,#2c1606 100%)",
        boxShadow: "0 8px 18px rgba(0,0,0,0.5)",
      }}
    />
    {[0, W + 22].map((l) => (
      <div
        key={l}
        style={{
          position: "absolute",
          left: l,
          top: 0,
          width: 14,
          height: 30,
          borderRadius: 7,
          background: "linear-gradient(180deg,#5a3410,#e0b25e 50%,#5a3410)",
        }}
      />
    ))}
  </div>
);

export const CartaoLateral: React.FC<CartaoProps> = ({ ini, titulo, tt, itens, final }) => {
  const f = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const fr = (s: number) => (s - ini) * fps;

  const comIcone = itens.some((i) => i.icone);
  const LINHA = comIcone ? 82 : 92;
  const H = 34 + 64 + itens.length * LINHA + (final ? 150 : 20) + 26;

  // entrada: desliza da direita e desenrola na vertical; saída: enrola e some
  const entra = spring({ frame: f, fps, config: { damping: 18, stiffness: 120 } });
  const abre = interpolate(f, [4, 22], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const fecha = interpolate(f, [durationInFrames - 16, durationInFrames - 2], [0, 1], { ...clamp, easing: Easing.in(Easing.cubic) });
  const h = 24 + (H - 24) * abre * (1 - fecha);
  const x = (1 - entra) * 140;
  const op = interpolate(f, [0, 6, durationInFrames - 5, durationInFrames], [0, 1, 1, 0], clamp);
  const conteudoOp = interpolate(f, [durationInFrames - 20, durationInFrames - 12], [1, 0], clamp);

  const t0 = tt !== undefined ? fr(tt) : 12;
  const tituloChars = interpolate(f, [t0, t0 + Math.max(14, titulo.length * 1.2)], [0, titulo.length], clamp);

  return (
    <AbsoluteFill style={{ backgroundColor: "transparent" }}>
      <div
        style={{
          position: "absolute",
          right: DIREITA,
          top: CENTRO_Y - h / 2,
          width: W,
          height: h,
          opacity: op,
          transform: `translateX(${x}px)`,
        }}
      >
        <div
          style={{
            position: "absolute",
            inset: 0,
            overflow: "hidden",
            borderRadius: 4,
            background: "radial-gradient(ellipse at 50% 45%, rgba(243,226,184,0.97) 0%, rgba(228,203,146,0.97) 62%, rgba(190,150,85,0.97) 100%)",
            boxShadow: "inset 0 0 50px rgba(90,50,15,0.6), inset 0 0 10px rgba(60,30,5,0.8), 0 18px 44px rgba(0,0,0,0.55)",
          }}
        >
          <svg width="100%" height="100%" style={{ position: "absolute", inset: 0, mixBlendMode: "multiply", opacity: 0.45 }}>
            <filter id="ruidoC">
              <feTurbulence type="fractalNoise" baseFrequency="0.03 0.012" numOctaves="4" seed="9" />
              <feColorMatrix values="0 0 0 0 0.55  0 0 0 0 0.38  0 0 0 0 0.18  0 0 0 0.9 0" />
            </filter>
            <rect width="100%" height="100%" filter="url(#ruidoC)" />
          </svg>

          <div
            style={{
              position: "absolute",
              left: 0,
              top: (h - H) / 2,
              width: W,
              height: H,
              padding: "34px 38px 26px",
              boxSizing: "border-box",
              opacity: conteudoOp,
            }}
          >
            {/* título */}
            <div
              style={{
                fontFamily: cinzel,
                fontWeight: 700,
                fontSize: titulo.length > 18 ? 22 : 28,
                letterSpacing: titulo.length > 18 ? 2 : 4,
                color: VERMELHO,
                textAlign: "center",
                height: 40,
                lineHeight: "40px",
                whiteSpace: "nowrap",
              }}
            >
              {titulo.split("").map((c, i) => (
                <span key={i} style={{ opacity: Math.max(0, Math.min(1, tituloChars - i)) }}>
                  {c}
                </span>
              ))}
            </div>
            <div
              style={{
                height: 2,
                margin: "8px auto 14px",
                width: `${interpolate(f, [t0 + 4, t0 + 20], [0, 70], clamp)}%`,
                background: "linear-gradient(90deg, transparent, #9a6a2a, transparent)",
              }}
            />

            {/* itens */}
            {itens.map((it, i) => {
              const a = fr(it.t);
              const p = interpolate(f, [a, a + 10], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
              const ic = interpolate(f, [a, a + 18], [0, 1], clamp);
              const subP = it.sub ? interpolate(f, [fr(it.ts ?? it.t), fr(it.ts ?? it.t) + 8], [0, 1], clamp) : 0;
              const r = it.risca !== undefined ? interpolate(f, [fr(it.risca), fr(it.risca) + 8], [0, 1], { ...clamp, easing: Easing.out(Easing.quad) }) : 0;
              return (
                <div
                  key={i}
                  style={{
                    position: "relative",
                    height: LINHA,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: comIcone ? "flex-start" : "center",
                    gap: 20,
                    opacity: p * (1 - 0.45 * r),
                    transform: `translateX(${(1 - p) * 30}px)`,
                  }}
                >
                  {it.icone && <Icone nome={it.icone} p={ic} />}
                  <div style={{ display: "flex", alignItems: "baseline", gap: 14 }}>
                    <span style={{ fontFamily: cinzel, fontWeight: 700, fontSize: comIcone ? 30 : 46, color: INK, letterSpacing: comIcone ? 1 : 4 }}>
                      {it.texto}
                    </span>
                    {it.sub && (
                      <span style={{ fontFamily: fell, fontStyle: "italic", fontSize: comIcone ? 26 : 34, color: "#5a3a1c", opacity: subP }}>
                        {it.sub}
                      </span>
                    )}
                  </div>
                  {r > 0 && (
                    <svg width={W - 76} height={LINHA} style={{ position: "absolute", left: 0, top: 0 }}>
                      <path
                        d={`M 4 ${LINHA / 2 + 6} Q ${(W - 76) / 2} ${LINHA / 2 - 4} ${W - 80} ${LINHA / 2 + 2}`}
                        pathLength={1}
                        stroke={VERMELHO}
                        strokeWidth={4}
                        strokeLinecap="round"
                        fill="none"
                        strokeDasharray={1}
                        strokeDashoffset={1 - r}
                      />
                    </svg>
                  )}
                </div>
              );
            })}

            {/* conclusão */}
            {final && (() => {
              const a = fr(final.t);
              const s = spring({ frame: f - a, fps, config: { damping: 11, stiffness: 160 } });
              const brilho = interpolate(f, [a, a + 6, a + 30], [0, 1, 0], clamp);
              const subP = final.sub ? interpolate(f, [fr(final.ts ?? final.t), fr(final.ts ?? final.t) + 10], [0, 1], clamp) : 0;
              const grande = final.texto.length <= 8;
              return (
                <div style={{ marginTop: 14, textAlign: "center", opacity: f >= a ? 1 : 0 }}>
                  <div
                    style={{
                      height: 2,
                      margin: "0 auto 12px",
                      width: `${70 * Math.min(1, s)}%`,
                      background: "linear-gradient(90deg, transparent, #9a6a2a, transparent)",
                    }}
                  />
                  {final.pre && (
                    <div style={{ fontFamily: fell, fontStyle: "italic", fontSize: 26, color: "#5a3a1c", opacity: Math.min(1, s) }}>{final.pre}</div>
                  )}
                  <div
                    style={{
                      fontFamily: cinzel,
                      fontWeight: 700,
                      fontSize: grande ? 56 : 38,
                      letterSpacing: grande ? 6 : 3,
                      color: VERMELHO,
                      transform: `scale(${0.6 + 0.4 * s})`,
                      textShadow: `0 0 ${18 * brilho}px rgba(255,214,120,${0.9 * brilho})`,
                      lineHeight: 1.15,
                    }}
                  >
                    {final.texto}
                  </div>
                  {final.sub && (
                    <div style={{ fontFamily: fell, fontStyle: "italic", fontSize: 26, color: "#5a3a1c", opacity: subP, marginTop: 4 }}>{final.sub}</div>
                  )}
                </div>
              );
            })()}
          </div>
        </div>
        <Vara top={-15} />
        <Vara top={h - 15} />
      </div>
    </AbsoluteFill>
  );
};
