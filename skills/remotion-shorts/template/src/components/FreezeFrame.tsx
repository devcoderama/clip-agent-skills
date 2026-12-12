import React from "react";
import {spring, useCurrentFrame, useVideoConfig} from "remotion";

// (j) Freeze frame — freeze + arrow/circle overlay.
// One frozen frame (extracted with ffmpeg `select`, see teknik-j.md)
// shown as an image over the playing video, with an arrow or circle
// pointing at the detail. Show 1-3 seconds only — longer and viewers
// think the video froze. Ref 4 requirement: the frozen frame must be
// from the EXACT SAME angle as the clip below it.
//
// Example usage [tested — sample render 4 Dec 2026, see report §5.3]:
//   <FreezeFrame
//     src={staticFile("freeze.jpg")}
//     arrow={{fromX: 700, fromY: 300, toX: 540, toY: 900}}
//     caption="LOOK AT HIS HANDS"
//   />
//   <FreezeFrame src={staticFile("freeze.jpg")} circle={{x: 540, y: 900, r: 130}} />

export const FreezeFrame: React.FC<{
	/** Frozen frame path (e.g. staticFile("freeze.jpg")). */
	src: string;
	/** Pointer arrow: from (fromX, fromY) to the detail point (toX, toY). */
	arrow?: {fromX: number; fromY: number; toX: number; toY: number};
	/** Pointer circle around the detail (center x,y + radius). */
	circle?: {x: number; y: number; r: number};
	/** Small caption below the frozen frame. */
	caption?: string;
	/** Frozen frame width (px). Default 864 (80% of frame width). */
	width?: number;
	/** Frozen frame height (px). Default 1536. */
	height?: number;
	/** Arrow/circle color. Default #FFD60A. */
	accent?: string;
}> = ({src, arrow, circle, caption, width = 864, height = 1536, accent = "#FFD60A"}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const scale = spring({
		frame,
		fps,
		config: {damping: 13, stiffness: 120},
		from: 0.9,
		to: 1,
	});

	// Arrowhead: triangle at the tip (toX, toY) following the arrow direction.
	const arrowHead = arrow
		? (() => {
				const dx = arrow.toX - arrow.fromX;
				const dy = arrow.toY - arrow.fromY;
				const angle = (Math.atan2(dy, dx) * 180) / Math.PI;
				return {angle};
		  })()
		: null;

	return (
		<div
			style={{
				flex: 1,
				position: "relative",
				display: "flex",
				alignItems: "center",
				justifyContent: "center",
				backgroundColor: "#000",
			}}
		>
			<img
				src={src}
				alt=""
				style={{
					width,
					height,
					objectFit: "cover",
					borderRadius: 24,
					boxShadow: "0 24px 60px rgba(0,0,0,0.6)",
					transform: `scale(${scale}) rotate(-1.5deg)`,
				}}
			/>
			{arrow ? (
				<svg
					style={{position: "absolute", inset: 0, width: 1080, height: 1920, pointerEvents: "none"}}
					viewBox="0 0 1080 1920"
				>
					<line
						x1={arrow.fromX}
						y1={arrow.fromY}
						x2={arrow.toX}
						y2={arrow.toY}
						stroke={accent}
						strokeWidth={14}
						strokeLinecap="round"
					/>
					<circle cx={arrow.toX} cy={arrow.toY} r={14} fill={accent} />
					<g transform={`translate(${arrow.toX} ${arrow.toY}) rotate(${arrowHead?.angle ?? 0})`}>
						<path d="M0 0 L-34 -16 L-34 16 Z" fill={accent} />
					</g>
				</svg>
			) : null}
			{circle ? (
				<div
					style={{
						position: "absolute",
						left: circle.x - circle.r,
						top: circle.y - circle.r,
						width: circle.r * 2,
						height: circle.r * 2,
						borderRadius: "50%",
						border: `8px solid ${accent}`,
					}}
				/>
			) : null}
			{caption ? (
				<div
					style={{
						position: "absolute",
						bottom: 120,
						left: 0,
						right: 0,
						display: "flex",
						justifyContent: "center",
					}}
				>
					<span
						style={{
							backgroundColor: "rgba(0,0,0,0.85)",
							color: "#fff",
							fontFamily: "Montserrat, 'Arial Black', sans-serif",
							fontWeight: 800,
							fontSize: 44,
							padding: "12px 30px",
							borderRadius: 999,
						}}
					>
						{caption}
					</span>
				</div>
			) : null}
		</div>
	);
};
