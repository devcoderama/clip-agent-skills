import React from "react";
import {useCurrentFrame} from "remotion";

export type Word = {
	word: string;
	start: number;
	end: number;
	fact: number;
};

const CHUNK_SIZE = 5; // Max 5 words per chunk (skill rule)

export const Karaoke: React.FC<{words: Word[]; fps: number}> = ({
	words,
	fps,
}) => {
	const frame = useCurrentFrame();
	const t = frame / fps;

	// Active word = the word being spoken at second t.
	let activeIdx = words.findIndex((w) => t >= w.start && t < w.end);
	if (activeIdx === -1) {
		activeIdx = t < (words[0]?.start ?? 0) ? 0 : words.length - 1;
	}
	const chunkStart = Math.floor(activeIdx / CHUNK_SIZE) * CHUNK_SIZE;
	const chunk = words.slice(chunkStart, chunkStart + CHUNK_SIZE);

	return (
		<div
			style={{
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
							// Karaoke = COLOR CHANGE ONLY (repo rule): the active word
							// only changes color — no scale/pop-in/size
							// change. Padding between words keeps them from sticking.
							fontSize: 64,
							color: isActive ? "#FFD60A" : isPast ? "#FFFFFF" : "#9A9A9A",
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
