import React from "react";
import {useCurrentFrame} from "remotion";

export type Word = {
	word: string;
	start: number;
	end: number;
	fact: number;
};

const CHUNK_SIZE = 5; // Maks 5 kata per chunk (aturan skill)

export const Karaoke: React.FC<{words: Word[]; fps: number}> = ({
	words,
	fps,
}) => {
	const frame = useCurrentFrame();
	const t = frame / fps;

	// Kata aktif = kata yang sedang diucapkan pada detik t.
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
							// Karaoke = GANTI WARNA SAJA (aturan repo): kata aktif
							// hanya berubah warna — tanpa scale/pop-in/perubahan
							// ukuran. Padding antar kata mencegah kata menempel.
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
