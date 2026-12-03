import React from "react";
import {interpolate, spring, useCurrentFrame, useVideoConfig} from "remotion";

// (b) Pill caption — frasa pendek (2-4 kata) dalam pill membulat.
// Background gelap, teks putih, pop-in spring, hilang setelah 1-2 detik.
// Bukan untuk kalimat panjang (>4 kata) — pill jadi terlalu lebar.
// (lihat teknik-b.md; pill membulat hanya bisa di Remotion, bukan ffmpeg.)
//
// Contoh pakai [teruji — render contoh 4 Des 2026, lihat laporan §5.3]:
//   <PillCaption text="TETAP FOKUS" />
//   <PillCaption text="3 FAKTA" top={420} accent="#FFD60A" />

export const PillCaption: React.FC<{
	/** Frasa pendek, 2-4 kata. */
	text: string;
	/** Posisi atas pill (px, frame 1080x1920). Default 1150. */
	top?: number;
	/** Ukuran font px. Default 44. */
	fontSize?: number;
	/** Warna latar pill. Default rgba(0,0,0,0.85). */
	background?: string;
	/** Warna teks. Default putih. */
	color?: string;
	/** Warna aksen garis bawah pill (opsional). */
	accent?: string;
	/** Durasi tampil (frame). Default 60 (2 dtk @30fps). */
	durationInFrames?: number;
}> = ({
	text,
	top = 1150,
	fontSize = 44,
	background = "rgba(0,0,0,0.85)",
	color = "#FFFFFF",
	accent,
	durationInFrames = 60,
}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const scale = spring({frame, fps, config: {damping: 12, stiffness: 160}});
	// Fade-out halus 8 frame terakhir; di luar durasi, pill hilang.
	const opacity = interpolate(
		frame,
		[0, durationInFrames - 8, durationInFrames],
		[1, 1, 0],
		{extrapolateLeft: "clamp", extrapolateRight: "clamp"},
	);

	return (
		<div
			style={{
				position: "absolute",
				top,
				left: 0,
				right: 0,
				display: "flex",
				justifyContent: "center",
				transform: `scale(${scale})`,
				opacity,
			}}
		>
			<span
				style={{
					backgroundColor: background,
					color,
					fontFamily: "Montserrat, 'Arial Black', sans-serif",
					fontWeight: 800,
					fontSize,
					padding: "12px 28px",
					borderRadius: 999,
					borderBottom: accent ? `6px solid ${accent}` : undefined,
					whiteSpace: "nowrap",
				}}
			>
				{text}
			</span>
		</div>
	);
};
