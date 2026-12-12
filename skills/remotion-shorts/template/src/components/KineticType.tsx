import React from "react";
import {spring, useCurrentFrame, useVideoConfig} from "remotion";

// (a) Kinetic typography — giant words + mixed fonts.
// Keywords shown BIG (filling the frame width), entering with a spring,
// each word may use a different font/color. Keywords only (hook, numbers,
// punchline) — not for long sentences (see teknik-a.md).
//
// Example usage [tested — sample render 4 Dec 2026, see report §5.3]:
//   <KineticType
//     words={[
//       {text: "QUALITY", font: "Anton, 'Arial Black', sans-serif", size: 170},
//       {text: "NOT", size: 110},
//       {text: "QUANTITY", color: "#FF3B30", size: 150},
//     ]}
//   />
// Rule: max 2 fonts per screen; only keywords get a contrast color.

export type KineticWord = {
	text: string;
	/** CSS font per word. Default Montserrat ExtraBold. */
	font?: string;
	/** Word color. Default white; contrast color for keywords only. */
	color?: string;
	/** Font size px. Default 140. */
	size?: number;
};

const DEFAULT_FONT = "Montserrat, 'Arial Black', sans-serif";

export const KineticType: React.FC<{
	words: KineticWord[];
	/** Vertical gap between words (px). Default 10. */
	gap?: number;
	/** Block top position (px, 1080x1920 frame). Default 640 (center). */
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
				// Each word enters in sequence (4-frame stagger), spring scale 0.6 -> 1.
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
