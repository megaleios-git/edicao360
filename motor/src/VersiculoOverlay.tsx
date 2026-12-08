import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { INK, cinzel, clamp, fell } from "./estilo";

// Camada transparente: pergaminho que se abre na faixa de baixo da tela (abaixo do rosto),
// escreve o versículo citado na aula (ACF) e se fecha. Renderizada com alfa e sobreposta à aula.

export type VersiculoProps = {
  texto: string;
  referencia: string;
  duracao: number; // segundos na tela
};

const W = 1440;
const ABRE = 16;
const FECHA = 14;

const Rolo: React.FC<{ x: number; h: number }> = ({ x, h }) => (
  <div style={{ position: "absolute", left: x, top: -22, width: 40, height: h + 44 }}>
    <div
      style={{
        position: "absolute",
        left: 4,
        top: 14,
        width: 32,
        height: h + 16,
        borderRadius: 16,
        background: "linear-gradient(90deg,#3b200c 0%,#8a5428 35%,#c88d4f 50%,#7a4720 70%,#2c1606 100%)",
        boxShadow: "0 8px 20px rgba(0,0,0,0.55)",
      }}
    />
    {[0, h + 26].map((t) => (
      <div
        key={t}
        style={{
          position: "absolute",
          left: 0,
          top: t,
          width: 40,
          height: 18,
          borderRadius: 9,
          background: "linear-gradient(90deg,#5a3410,#e0b25e 50%,#5a3410)",
        }}
      />
    ))}
  </div>
);

export const VersiculoOverlay: React.FC<VersiculoProps> = ({ texto, referencia }) => {
  const f = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  const longo = texto.length > 230;
  const medio = texto.length > 140;
  const size = longo ? 33 : medio ? 37 : 42;
  const H = longo ? 300 : medio ? 250 : 210;

  const abre = interpolate(f, [0, ABRE], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const fecha = interpolate(f, [durationInFrames - FECHA, durationInFrames], [0, 1], { ...clamp, easing: Easing.in(Easing.cubic) });
  const w = 50 + (W - 50) * abre * (1 - fecha);
  const op = interpolate(f, [0, 5, durationInFrames - 4, durationInFrames], [0, 1, 1, 0], clamp);

  const escrever = Math.min(55, Math.max(28, texto.length * 0.22));
  const chars = interpolate(f, [ABRE - 4, ABRE - 4 + escrever], [0, texto.length], clamp);
  const refOp = interpolate(f, [ABRE + escrever - 8, ABRE + escrever + 4], [0, 1], clamp);
  const textoOp = interpolate(f, [durationInFrames - FECHA - 6, durationInFrames - FECHA + 2], [1, 0], clamp);

  return (
    <AbsoluteFill style={{ backgroundColor: "transparent" }}>
      <div
        style={{
          position: "absolute",
          left: (1920 - w) / 2,
          bottom: 42,
          width: w,
          height: H,
          opacity: op,
        }}
      >
        <div
          style={{
            position: "absolute",
            inset: 0,
            overflow: "hidden",
            borderRadius: 4,
            background: "radial-gradient(ellipse at 50% 50%, rgba(243,226,184,0.97) 0%, rgba(228,203,146,0.97) 60%, rgba(190,150,85,0.97) 100%)",
            boxShadow: "inset 0 0 60px rgba(90,50,15,0.6), inset 0 0 12px rgba(60,30,5,0.8), 0 18px 50px rgba(0,0,0,0.55)",
          }}
        >
          <svg width="100%" height="100%" style={{ position: "absolute", inset: 0, mixBlendMode: "multiply", opacity: 0.45 }}>
            <filter id="ruidoV">
              <feTurbulence type="fractalNoise" baseFrequency="0.012 0.03" numOctaves="4" seed="5" />
              <feColorMatrix values="0 0 0 0 0.55  0 0 0 0 0.38  0 0 0 0 0.18  0 0 0 0.9 0" />
            </filter>
            <rect width="100%" height="100%" filter="url(#ruidoV)" />
          </svg>
          <div
            style={{
              position: "absolute",
              left: (w - W) / 2,
              top: 0,
              width: W,
              height: H,
              display: "flex",
              flexDirection: "column",
              justifyContent: "center",
              alignItems: "center",
              padding: "0 90px",
              boxSizing: "border-box",
              textAlign: "center",
              opacity: textoOp,
            }}
          >
            <div style={{ fontFamily: fell, fontStyle: "italic", fontSize: size, color: INK, lineHeight: 1.28 }}>
              {texto.split("").map((c, i) => {
                const a = Math.max(0, Math.min(1, chars - i));
                return (
                  <span key={i} style={{ opacity: a, filter: a < 1 ? `blur(${(1 - a) * 4}px)` : undefined }}>
                    {c}
                  </span>
                );
              })}
            </div>
            <div
              style={{
                marginTop: 12,
                fontFamily: cinzel,
                fontWeight: 700,
                fontSize: 26,
                letterSpacing: 5,
                color: "#7a1d12",
                opacity: refOp,
              }}
            >
              {referencia.toUpperCase()} <span style={{ fontWeight: 600, fontSize: 18, letterSpacing: 3, opacity: 0.75 }}>· ACF</span>
            </div>
          </div>
        </div>
        <Rolo x={-20} h={H} />
        <Rolo x={w - 20} h={H} />
      </div>
    </AbsoluteFill>
  );
};
