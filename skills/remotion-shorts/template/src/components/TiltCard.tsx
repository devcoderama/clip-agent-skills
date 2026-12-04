import React from "react";
import {spring, useCurrentFrame, useVideoConfig} from "remotion";

// (f) Kartu 3D miring + rounded corner + drop shadow.
// Video/gambar sebagai "kartu" melayang di atas background polos.
// Ini 2.5D (perspective + rotateX/rotateY CSS), BUKAN 3D camera beneran
// (lihat SKILL.md §7). Miring jangan >~20 derajat (lihat teknik-f.md).
// Rounded corner + drop shadow di ffmpeg sangat rumit — di Remotion
// hanya CSS; karena itu komponen ini jalur yang disarankan.
//
// Contoh pakai [teruji — render contoh 4 Des 2026, lihat laporan §5.3]:
//   <TiltCard background="#EDEDED">
//     <div style={{flex: 1, background: "linear-gradient(160deg,#FFD60A,#FF3B30)"}} />
//   </TiltCard>
//   <TiltCard label="SEBELUM" rotateY={-14}>…</TiltCard>

export const TiltCard: React.FC<{
	children: React.ReactNode;
	/** Background di belakang kartu. Default #EDEDED (abu-abu terang). */
	background?: string;
	/** Label kecil di atas kartu (mis. "SEBELUM" / "SESUDAH"). */
	label?: string;
	/** Lebar kartu (px). Default 880. */
	width?: number;
	/** Tinggi kartu (px). Default 1100. */
	height?: number;
	/** Sudut rotateY akhir (derajat). Default -10. */
	rotateY?: number;
	/** Sudut rotateX akhir (derajat). Default 6. */
	rotateX?: number;
	/** Radius sudut (px). Default 32. */
	radius?: number;
}> = ({
	children,
	background = "#EDEDED",
	label,
	width = 880,
	height = 1100,
	rotateY = -10,
	rotateX = 6,
	radius = 32,
}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	// Kartu masuk: rotateY -18 -> target dengan spring.
	const progress = spring({
		frame,
		fps,
		config: {damping: 14, stiffness: 90},
		from: 0,
		to: 1,
	});
	const currentRotateY = -18 + (rotateY - -18) * progress;

	return (
		<div
			style={{
				flex: 1,
				background,
				display: "flex",
				flexDirection: "column",
				alignItems: "center",
				justifyContent: "center",
				gap: 28,
				perspective: 1200,
			}}
		>
			{label ? (
				<span
					style={{
						backgroundColor: "#111",
						color: "#fff",
						fontFamily: "Montserrat, 'Arial Black', sans-serif",
						fontWeight: 800,
						fontSize: 40,
						letterSpacing: 4,
						padding: "12px 30px",
						borderRadius: 999,
					}}
				>
					{label}
				</span>
			) : null}
			<div
				style={{
					width,
					height,
					borderRadius: radius,
					overflow: "hidden",
					boxShadow: "0 30px 80px rgba(0,0,0,0.35)",
					transform: `perspective(1200px) rotateX(${rotateX}deg) rotateY(${currentRotateY}deg)`,
				}}
			>
				{children}
			</div>
		</div>
	);
};
