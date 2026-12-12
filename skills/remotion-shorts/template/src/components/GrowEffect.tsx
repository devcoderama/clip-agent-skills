import React from "react";
import {spring, useCurrentFrame, useVideoConfig} from "remotion";

// (k) Grow effect — object scales into the frame.
// A ready-made PNG cutout "grows" into a clean plate (matching empty
// background). Full rotoscoping is NOT possible in Remotion — use a
// ready-made PNG cutout (remove.bg / Photoshop / green screen + chromakey).
// Scale 0 -> 1 in ~1 second with spring overshoot (damping 14,
// stiffness 160) so it feels like "growing", not stiff (see teknik-k.md).
//
// Example usage [tested — sample render 4 Dec 2026, see report §5.3]:
//   <GrowEffect src={staticFile("object.png")} label="IMMORTAL JELLYFISH">
//     <div style={{flex: 1, background: "linear-gradient(180deg,#0B3D66,#04121F)"}} />
//   </GrowEffect>

export const GrowEffect: React.FC<{
	/** Object PNG cutout path (e.g. staticFile("object.png")). */
	src: string;
	/** Clean plate: empty background behind the object. */
	children: React.ReactNode;
	/** Final object width (px). Default 800. */
	width?: number;
	/** Small label below the object (optional). */
	label?: string;
	/** Object vertical position: "center" | "bottom". Default "center". */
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
