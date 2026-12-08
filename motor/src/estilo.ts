import { loadFont as loadCinzel } from "@remotion/google-fonts/Cinzel";
import { loadFont as loadFell } from "@remotion/google-fonts/IMFellEnglish";

// Identidade da série Jornada Bíblica 365: Cinzel nos títulos, IM Fell itálico no texto, tinta marrom.
export const cinzel = loadCinzel("normal", { weights: ["600", "700"], subsets: ["latin"] }).fontFamily;
export const fell = loadFell("italic", { subsets: ["latin"] }).fontFamily;
export const INK = "#3a2210";
export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
