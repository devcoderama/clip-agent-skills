import React from "react";
import {interpolate, spring, useCurrentFrame, useVideoConfig} from "remotion";

// (b) Pill caption — short phrase (2-4 words) in a rounded pill.
// Dark background, white text, pop-in spring, gone after 1-2 seconds.
// Not for long sentences (>4 words) — the pill gets too wide.
// (see teknik-b.md; rounded pills only work in Remotion, not ffmpeg.)
//
// Example usage [tested — sample render 4 Dec 2026, see report §5.3]:
//   <PillCaption text="STAY FOCUSED" />
//   <PillCaption text="3 FACTS" top={420} accent="#FFD60A" />

export const PillCaption: React.FC<{
	/** Short phrase, 2-4 words. */
	text: string;
	/** Pill top position (px, 1080x1920 frame). Default 1150. */
	top?: number;
	/** Font size px. Default 44. */
	fontSize?: number;
	/** Pill background color. Default rgba(0,0,0,0.85). */
	background?: string;
	/** Text color. Default white. */
	color?: string;
	/** Pill bottom-line accent color (optional). */
	accent?: string;
	/** Display duration (frames). Default 60 (2s @30fps). */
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
	// Gentle fade-out over the last 8 frames; past the duration, pill is gone.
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
