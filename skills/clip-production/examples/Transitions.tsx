// Transitions.tsx — contoh komponen transisi Remotion (clip-production)
// Status: [dari-repo] — dipindah dari transitions.md, BELUM diuji render.
// Cara uji: masukkan ke proyek Remotion (lihat skills/remotion-shorts),
// render 1 komposisi 1080x1920 @30fps, cek frame di tiap transisi.
//
// Aturan yang dipakai komponen ini:
// - 1 transisi per ±5 detik; 2-3 gaya per video; hard cut sebagai default.
// - Transisi mengikuti beat (prop `startFrame`), bukan asal potong.
// - Ganti scene = ganti gambar yang benar-benar berbeda (bukan re-zoom/re-tint).

import React from "react";
import {
  AbsoluteFill,
  Img,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// ---------------------------------------------------------------------------
// Transition — slide antar scene (0,3 detik = 9 frame @30fps)
// Pakai: bungkus tiap scene; scene masuk dari kanan saat frame >= startFrame.
// ---------------------------------------------------------------------------
export const Transition: React.FC<{
  startFrame: number;
  durationInFrames?: number;
  children: React.ReactNode;
}> = ({ startFrame, durationInFrames = 9, children }) => {
  const frame = useCurrentFrame();
  const slide = interpolate(
    frame,
    [startFrame, startFrame + durationInFrames],
    [100, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  return (
    <AbsoluteFill style={{ transform: `translateX(${slide}%)` }}>
      {children}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------------
// PunchIn — zoom punch-in spring (terasa organik, gaya video AI)
// Pakai: di punchline / reaksi / momen kunci. scale 1 -> 1.08.
// ---------------------------------------------------------------------------
export const PunchIn: React.FC<{
  startFrame: number;
  maxScale?: number;
  children: React.ReactNode;
}> = ({ startFrame, maxScale = 1.08, children }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const zoom = spring({
    frame: frame - startFrame,
    fps,
    config: { damping: 100, stiffness: 200 },
  });
  const scale = interpolate(zoom, [0, 1], [1, maxScale]);
  return (
    <AbsoluteFill style={{ transform: `scale(${scale})` }}>
      {children}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------------
// Shake — goyang impact (6 frame @30fps = 0,2 detik)
// Pakai: pukulan, gol, ledakan, "MATI!". Hanya di momen SANGAT pendek.
// ---------------------------------------------------------------------------
export const Shake: React.FC<{
  startFrame: number;
  durationInFrames?: number;
  magnitude?: number;
  children: React.ReactNode;
}> = ({ startFrame, durationInFrames = 6, magnitude = 6, children }) => {
  const frame = useCurrentFrame();
  const local = frame - startFrame;
  const active = local >= 0 && local < durationInFrames ? 1 : 0;
  const shakeX = Math.sin(local * 2.5) * magnitude * active;
  const shakeY = Math.cos(local * 2.2) * magnitude * 0.6 * active;
  return (
    <AbsoluteFill
      style={{ transform: `translateX(${shakeX}px) translateY(${shakeY}px)` }}
    >
      {children}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------------
// Flash — flash putih di beat (4 frame @30fps ~ 0,13 detik)
// Pakai: beat drop, gol, momen "wow". Opacity 0.9 -> 0.
// ---------------------------------------------------------------------------
export const Flash: React.FC<{
  beatFrame: number;
  durationInFrames?: number;
}> = ({ beatFrame, durationInFrames = 4 }) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(
    frame,
    [beatFrame, beatFrame + durationInFrames],
    [0.9, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  return (
    <AbsoluteFill
      style={{ backgroundColor: "white", opacity, pointerEvents: "none" }}
    />
  );
};

// ---------------------------------------------------------------------------
// Contoh pemakaian (komposisi 1080x1920 @30fps):
//
// <AbsoluteFill>
//   <Img src={sceneA} />                                    {/* scene 1 */}
//   <Transition startFrame={90}>                            {/* masuk di 3 dtk */}
//     <Img src={sceneB} />
//   </Transition>
//   <PunchIn startFrame={120}>                              {/* punchline di 4 dtk */}
//     <Img src={sceneB} />
//   </PunchIn>
//   <Shake startFrame={150}>                                {/* impact di 5 dtk */}
//     <Img src={sceneB} />
//   </Shake>
//   <Flash beatFrame={150} />                               {/* flash di beat yang sama */}
// </AbsoluteFill>
//
// Catatan: ganti `Img` + `src` dengan footage/scene sebenarnya.
// Jangan pakai Transition + PunchIn + Shake + Flash sekaligus di satu
// momen — pilih 1-2 yang paling pas (lihat matriks di transitions.md).
// ---------------------------------------------------------------------------
