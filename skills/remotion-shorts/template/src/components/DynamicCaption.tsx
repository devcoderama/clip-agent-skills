import React from "react";
import {useCurrentFrame} from "remotion";
import type {Word} from "./Karaoke";

// (l) Caption posisi dinamis + safe zone.
// Caption kata-per-kata yang POSISINYA BERPINDAH mengikuti aksi — pindah
// hanya saat aksi benar-benar di zona caption, bukan tiap kata.
// Aturan karaoke repo TETAP berlaku: kata aktif HANYA berubah warna
// (tanpa blink, tanpa pop-in scale). Posisi mengikuti preset:
//   - "shorts-only": tepi bawah caption y1500-1560 (top default 1330
//     untuk 2 baris); jangan pernah set top > 1450.
//   - "cross-post": tepi bawah y<=1248 (top default 980 untuk 2 baris).
// (lihat teknik-l.md + caption-preset.md; angka di sini mengikuti preset.)
//
// Contoh pakai [teruji — render contoh 4 Des 2026, lihat laporan §5.3]:
//   <DynamicCaption
//     words={words} fps={30} preset="shorts-only"
//     segments={[{start: 0, end: 2, top: 1330}, {start: 2, end: 4, top: 300}]}
//   />
// Segmen ke-2 memindahkan caption ke ATAS karena aksi sedang di bawah.

export type CaptionSegment = {
	/** Awal segmen (detik). */
	start: number;
	/** Akhir segmen (detik). */
	end: number;
	/** Posisi atas container caption (px, frame 1080x1920). */
	top: number;
};

const CHUNK_SIZE = 5; // Maks 5 kata per chunk (aturan skill)

const DEFAULT_TOP: Record<string, number> = {
	"shorts-only": 1330,
	"cross-post": 980,
};

export const DynamicCaption: React.FC<{
	words: Word[];
	fps: number;
	/** Preset safe zone. Default "shorts-only". */
	preset?: "shorts-only" | "cross-post";
	/** Segmen posisi: caption pindah top saat waktu masuk segmen. */
	segments?: CaptionSegment[];
	/** Warna kata aktif. Default kuning #FFD60A. */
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

	// Posisi dari segmen yang sedang aktif; bila tidak ada, pakai default preset.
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
							// Karaoke = GANTI WARNA SAJA (aturan repo).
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
