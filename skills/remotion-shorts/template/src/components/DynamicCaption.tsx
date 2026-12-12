import React from "react";
import {useCurrentFrame} from "remotion";
import type {Word} from "./Karaoke";

// (l) Dynamic-position caption + safe zone.
// Word-by-word caption whose POSITION MOVES with the action — move
// only when the action is really in the caption zone, not every word.
// Repo karaoke rule STILL applies: active word ONLY changes color
// (no blink, no pop-in scale). Position follows the preset:
//   - "shorts-only": caption bottom edge y1500-1560 (default top 1330
//     for 2 lines); never set top > 1450.
//   - "cross-post": bottom edge y<=1248 (default top 980 for 2 lines).
// (see teknik-l.md + caption-preset.md; numbers here follow the preset.)
//
// Example usage [tested — sample render 4 Dec 2026, see report §5.3]:
//   <DynamicCaption
//     words={words} fps={30} preset="shorts-only"
//     segments={[{start: 0, end: 2, top: 1330}, {start: 2, end: 4, top: 300}]}
//   />
// Segment 2 moves the caption UP because the action is at the bottom.

export type CaptionSegment = {
	/** Segment start (seconds). */
	start: number;
	/** Segment end (seconds). */
	end: number;
	/** Caption container top position (px, 1080x1920 frame). */
	top: number;
};

const CHUNK_SIZE = 5; // Max 5 words per chunk (skill rule)

const DEFAULT_TOP: Record<string, number> = {
	"shorts-only": 1330,
	"cross-post": 980,
};

export const DynamicCaption: React.FC<{
	words: Word[];
	fps: number;
	/** Preset safe zone. Default "shorts-only". */
	preset?: "shorts-only" | "cross-post";
	/** Position segments: caption moves to top when time enters a segment. */
	segments?: CaptionSegment[];
	/** Active word color. Default yellow #FFD60A. */
	activeColor?: string;
}> = ({words, fps, preset = "shorts-only", segments = [], activeColor = "#FFD60A"}) => {
	const frame = useCurrentFrame();
	const t = frame / fps;

	let activeIdx = words.findIndex((w) => t >= w.start && t < w.end);
	if (activeIdx === -1) {
		activeIdx = t < (words[0]?.start ?? 0) ? 0 : words.length - 1;
	}
	const chunkStart = Math.floor(activeIdx / CHUNK_SIZE) * CHUNK_SIZE;
	const chunk = words.slice(chunkStart, chunkStart + CHUNK_SIZE);

	// Position from the active segment; if none, use the preset default.
	const seg = segments.find((s) => t >= s.start && t < s.end);
	const top = seg ? seg.top : DEFAULT_TOP[preset];

	return (
		<div
			style={{
				position: "absolute",
				left: 0,
				right: 0,
				top,
				display: "flex",
				flexWrap: "wrap",
				justifyContent: "center",
				gap: 8,
				padding: "0 70px",
			}}
		>
			{chunk.map((w, i) => {
				const idx = chunkStart + i;
				const isActive = idx === activeIdx;
				const isPast = idx < activeIdx;
				return (
					<span
						key={`${w.word}-${idx}`}
						style={{
							fontFamily: "Montserrat, 'Arial Black', sans-serif",
							fontWeight: 800,
							// Karaoke = COLOR CHANGE ONLY (repo rule).
							fontSize: 64,
							color: isActive ? activeColor : isPast ? "#FFFFFF" : "#9A9A9A",
							padding: "0 10px",
							textShadow: "0 4px 0 rgba(0,0,0,0.55)",
							lineHeight: 1.15,
						}}
					>
						{w.word}
					</span>
				);
			})}
		</div>
	);
};
