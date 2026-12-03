import React from "react";
import {spring, useCurrentFrame, useVideoConfig} from "remotion";

// (k) Grow effect — objek scale masuk ke frame.
// PNG cutout siap-pakai "tumbuh" ke dalam clean plate (background kosong
// yang cocok). Rotoscope penuh TIDAK bisa di Remotion — pakai PNG cutout
// siap-pakai (remove.bg / Photoshop / green screen + chromakey).
// Scale 0 -> 1 dalam ~1 detik dengan overshoot spring (damping 14,
// stiffness 160) supaya terasa "tumbuh", bukan kaku (lihat teknik-k.md).
//
// Contoh pakai [teruji — render contoh 4 Des 2026, lihat laporan §5.3]:
//   <GrowEffect src={staticFile("object.png")} label="UBUR-UBUR ABADI">
//     <div style={{flex: 1, background: "linear-gradient(180deg,#0B3D66,#04121F)"}} />
//   </GrowEffect>

export const GrowEffect: React.FC<{
	/** Path PNG cutout objek (mis. staticFile("object.png")). */
	src: string;
	/** Clean plate: background kosong di belakang objek. */
	children: React.ReactNode;
	/** Lebar akhir objek (px). Default 800. */
	width?: number;
	/** Label kecil di bawah objek (opsional). */
	label?: string;
	/** Posisi vertikal objek: "center" | "bottom". Default "center". */
	position?: "center" | "bottom";
}> = ({src, children, width = 800, label, position = "center"}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const scale = spring({
		frame,
		fps,
		config: {damping: 14, stiffness: 160},
		from: 0,
		to: 1,
	});
	const opacity = frame < 2 ? frame / 2 : 1;

	return (
		<div style={{flex: 1, position: "relative", overflow: "hidden"}}>
			<div style={{position: "absolute", inset: 0}}>{children}</div>
			<div
				style={{
					position: "absolute",
					inset: 0,
					display: "flex",
					flexDirection: "column",
					alignItems: "center",
					justifyContent: position === "bottom" ? "flex-end" : "center",
					paddingBottom: position === "bottom" ? 220 : 0,
				}}
			>
				<img
					src={src}
					alt=""
					style={{
						width,
						transform: `scale(${scale})`,
						opacity,
						filter: "drop-shadow(0 24px 40px rgba(0,0,0,0.5))",
					}}
				/>
				{label ? (
					<span
						style={{
							marginTop: 24,
							backgroundColor: "rgba(0,0,0,0.8)",
							color: "#fff",
							fontFamily: "Montserrat, 'Arial Black', sans-serif",
							fontWeight: 800,
							fontSize: 44,
							padding: "12px 30px",
							borderRadius: 999,
						}}
					>
						{label}
					</span>
				) : null}
			</div>
		</div>
	);
};
