import React from "react";
import {spring, useCurrentFrame, useVideoConfig} from "remotion";

// (a) Kinetic typography — kata raksasa + font campuran.
// Kata kunci tampil BESAR (memenuhi lebar frame), masuk dengan spring,
// tiap kata boleh beda font/warna. Hanya untuk kata kunci (hook, angka,
// punchline) — bukan untuk kalimat panjang (lihat teknik-a.md).
//
// Contoh pakai [teruji — render contoh 4 Des 2026, lihat laporan §5.3]:
//   <KineticType
//     words={[
//       {text: "QUALITY", font: "Anton, 'Arial Black', sans-serif", size: 170},
//       {text: "BUKAN", size: 110},
//       {text: "KUANTITAS", color: "#FF3B30", size: 150},
//     ]}
//   />
// Aturan: maks 2 font per layar; kata kunci saja yang berwarna kontras.

export type KineticWord = {
	text: string;
	/** Font CSS per kata. Default Montserrat ExtraBold. */
	font?: string;
	/** Warna kata. Default putih; warna kontras hanya untuk kata kunci. */
	color?: string;
	/** Ukuran font px. Default 140. */
	size?: number;
};

const DEFAULT_FONT = "Montserrat, 'Arial Black', sans-serif";

export const KineticType: React.FC<{
	words: KineticWord[];
	/** Jarak vertikal antar kata (px). Default 10. */
	gap?: number;
	/** Posisi atas blok (px, frame 1080x1920). Default 640 (tengah). */
	top?: number;
}> = ({words, gap = 10, top = 640}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();

	return (
		<div
			style={{
				position: "absolute",
				top,
				left: 0,
				right: 0,
				display: "flex",
				flexDirection: "column",
				alignItems: "center",
				gap,
			}}
		>
			{words.map((w, i) => {
				// Tiap kata masuk berurutan (jeda 4 frame), spring scale 0.6 -> 1.
				const scale = spring({
					frame: frame - i * 4,
					fps,
					config: {damping: 12, stiffness: 140},
					from: 0.6,
					to: 1,
				});
				const opacity = Math.min(1, Math.max(0, (frame - i * 4) / 6));
				return (
					<div
						key={`${w.text}-${i}`}
						style={{
							fontFamily: w.font ?? DEFAULT_FONT,
							fontWeight: 800,
							fontSize: w.size ?? 140,
							color: w.color ?? "#FFFFFF",
							lineHeight: 1.05,
							textAlign: "center",
							textShadow: "0 6px 0 rgba(0,0,0,0.5)",
							transform: `scale(${scale})`,
							opacity,
							padding: "0 40px",
						}}
					>
						{w.text}
					</div>
				);
			})}
		</div>
	);
};
