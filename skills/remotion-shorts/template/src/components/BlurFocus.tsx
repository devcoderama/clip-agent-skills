import React from "react";
import {interpolate, spring, useCurrentFrame, useVideoConfig} from "remotion";

// (e) Blur-untuk-fokus — background/subjek di-blur sementara satu kata
// kunci tetap tajam di depan. Blur hanya di momen kata kunci (0,5-2 dtk),
// bukan sepanjang klip; sigma mulai dari 8, jangan >12 (lihat teknik-e.md).
// `children` = layer background (video/gambar/gradien); kata kunci di div
// terpisah sehingga TIDAK ikut blur.
//
// Contoh pakai [teruji — render contoh 4 Des 2026, lihat laporan §5.3]:
//   <BlurFocus keyword="INCORPORATE" keywordSize={100} blur={8}>
//     <div style={{flex: 1, background: "linear-gradient(160deg,#3a3a3a,#111)"}} />
//   </BlurFocus>
// Catatan: kata tunggal panjang (>10 huruf) turunkan keywordSize supaya
// tidak terpotong di tepi frame (cek frame render).

export const BlurFocus: React.FC<{
	children: React.ReactNode;
	/** Kata kunci yang tetap tajam di depan. */
	keyword: string;
	/** Sigma blur (px CSS). Default 8. */
	blur?: number;
	/** Warna kata kunci. Default putih. */
	keywordColor?: string;
	/** Ukuran font kata kunci (px). Default 140. */
	keywordSize?: number;
	/** Posisi atas kata kunci (px). Default 800 (tengah). */
	top?: number;
	/** Frame mulai blur (relatif terhadap awal komponen). Default 0. */
	startFrame?: number;
	/** Frame blur penuh tercapai. Default 10. */
	blurInFrames?: number;
}> = ({
	children,
	keyword,
	blur = 8,
	keywordColor = "#FFFFFF",
	keywordSize = 140,
	top = 800,
	startFrame = 0,
	blurInFrames = 10,
}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const blurPx = interpolate(
		frame,
		[startFrame, startFrame + blurInFrames],
		[0, blur],
		{extrapolateLeft: "clamp", extrapolateRight: "clamp"},
	);
	const scale = spring({
		frame: frame - startFrame,
		fps,
		config: {damping: 12, stiffness: 140},
		from: 0.6,
		to: 1,
	});

	return (
		<div style={{flex: 1, position: "relative", overflow: "hidden"}}>
			<div
				style={{
					position: "absolute",
					inset: 0,
					display: "flex",
					flexDirection: "column",
					filter: `blur(${blurPx}px)`,
					// Blur menyusutkan tepi visual — scale kecil menutup celahnya.
					transform: `scale(${1 + blurPx * 0.004})`,
				}}
			>
				{children}
			</div>
			<div
				style={{
					position: "absolute",
					top,
					left: 0,
					right: 0,
					textAlign: "center",
					fontFamily: "Montserrat, 'Arial Black', sans-serif",
					fontWeight: 800,
					fontSize: keywordSize,
					color: keywordColor,
					lineHeight: 1.05,
					textShadow: "0 6px 0 rgba(0,0,0,0.5)",
					transform: `scale(${scale})`,
					padding: "0 40px",
				}}
			>
				{keyword}
			</div>
		</div>
	);
};
