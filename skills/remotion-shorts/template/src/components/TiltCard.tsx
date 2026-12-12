import React from "react";
import {spring, useCurrentFrame, useVideoConfig} from "remotion";

// (f) Tilted 3D card + rounded corners + drop shadow.
// Video/image as a "card" floating over a plain background.
// This is 2.5D (CSS perspective + rotateX/rotateY), NOT a real 3D camera
// (see SKILL.md §7). Never tilt >~20 degrees (see teknik-f.md).
// Rounded corners + drop shadow in ffmpeg are very fiddly — in Remotion
// it is just CSS; that is why this component is the recommended path.
//
// Example usage [tested — sample render 4 Dec 2026, see report §5.3]:
//   <TiltCard background="#EDEDED">
//     <div style={{flex: 1, background: "linear-gradient(160deg,#FFD60A,#FF3B30)"}} />
//   </TiltCard>
//   <TiltCard label="BEFORE" rotateY={-14}>…</TiltCard>

export const TiltCard: React.FC<{
	children: React.ReactNode;
	/** Background behind the card. Default #EDEDED (light gray). */
	background?: string;
	/** Small label above the card (e.g. "BEFORE" / "AFTER"). */
	label?: string;
	/** Card width (px). Default 880. */
	width?: number;
	/** Card height (px). Default 1100. */
	height?: number;
	/** Final rotateY angle (degrees). Default -10. */
	rotateY?: number;
	/** Final rotateX angle (degrees). Default 6. */
	rotateX?: number;
	/** Corner radius (px). Default 32. */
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
	// Card entry: rotateY -18 -> target with a spring.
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
