// Transitions.tsx — example Remotion transition components (clip-production)
// Status: [from-repo] — moved from transitions.md, NOT render-tested yet.
// To test: drop into a Remotion project (see skills/remotion-shorts),
// render one 1080x1920 @30fps composition, check frames at each transition.
//
// Rules these components follow:
// - 1 transition per ~5 seconds; 2-3 styles per video; hard cut by default.
// - Transitions follow the beat (`startFrame` prop), not random cuts.
// - Scene change = a genuinely different image (not a re-zoom/re-tint).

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
// Transition — slide between scenes (0.3 seconds = 9 frames @30fps)
// Use: wrap each scene; the scene slides in from the right at frame >= startFrame.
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
// PunchIn — spring zoom punch-in (organic feel, AI-video style)
// Use: at punchlines / reactions / key moments. scale 1 -> 1.08.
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
// Shake — impact shake (6 frames @30fps = 0.2 seconds)
// Use: hits, goals, explosions, "DEAD!". Only for VERY short moments.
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
// Flash — white flash on the beat (4 frames @30fps ~0.13 seconds)
// Use: beat drops, goals, "wow" moments. Opacity 0.9 -> 0.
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
// Example usage (1080x1920 @30fps composition):
//
// <AbsoluteFill>
//   <Img src={sceneA} />                                    {/* scene 1 */}
//   <Transition startFrame={90}>                            {/* enters at 3s */}
//     <Img src={sceneB} />
//   </Transition>
//   <PunchIn startFrame={120}>                              {/* punchline at 4s */}
//     <Img src={sceneB} />
//   </PunchIn>
//   <Shake startFrame={150}>                                {/* impact at 5s */}
//     <Img src={sceneB} />
//   </Shake>
//   <Flash beatFrame={150} />                               {/* flash on the same beat */}
// </AbsoluteFill>
//
// Note: replace `Img` + `src` with the real footage/scene.
// Do not use Transition + PunchIn + Shake + Flash all at once in one
// moment — pick the 1-2 that fit best (see the matrix in transitions.md).
// ---------------------------------------------------------------------------
