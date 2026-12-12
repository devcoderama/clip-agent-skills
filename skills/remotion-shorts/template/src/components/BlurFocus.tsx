import React from "react";
import {interpolate, spring, useCurrentFrame, useVideoConfig} from "remotion";

// (e) Blur-for-focus — background/subject blurred while one keyword
// stays sharp in front. Blur only at the keyword moment (0.5-2s), not
// for the whole clip; sigma starts at 8, never >12 (see teknik-e.md).
// `children` = background layer (video/image/gradient); keyword in a
// separate div so it does NOT get blurred.
//
// Example usage [tested — sample render 4 Dec 2026, see report §5.3]:
//   <BlurFocus keyword="INCORPORATE" keywordSize={100} blur={8}>
//     <div style={{flex: 1, background: "linear-gradient(160deg,#3a3a3a,#111)"}} />
//   </BlurFocus>
// Note: for a long single word (>10 letters) lower keywordSize so it
// is not cut off at the frame edge (check the rendered frame).

export const BlurFocus: React.FC<{
	children: React.ReactNode;
	/** Keyword that stays sharp in front. */
	keyword: string;
	/** Sigma blur (px CSS). Default 8. */
	blur?: number;
	/** Keyword color. Default white. */
	keywordColor?: string;
	/** Keyword font size (px). Default 140. */
	keywordSize?: number;
	/** Keyword top position (px). Default 800 (center). */
	top?: number;
	/** Blur start frame (relative to component start). Default 0. */
	startFrame?: number;
	/** Frame where full blur is reached. Default 10. */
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
					// Blur shrinks the visual edges — a slight scale covers the gap.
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
