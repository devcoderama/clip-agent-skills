import React from "react";
import {interpolate, useCurrentFrame, useVideoConfig} from "remotion";

export const ProgressBar: React.FC = () => {
	const frame = useCurrentFrame();
	const {durationInFrames} = useVideoConfig();
	const progress = interpolate(frame, [0, durationInFrames], [0, 100]);

	return (
		<div
			style={{
				position: "absolute",
				left: 48,
				right: 48,
				bottom: 120,
				height: 14,
				borderRadius: 7,
				backgroundColor: "rgba(255,255,255,0.25)",
			}}
		>
			<div
				style={{
					width: `${progress}%`,
					height: "100%",
					borderRadius: 7,
					background: "linear-gradient(90deg, #FFD60A, #FF6B00)",
				}}
			/>
			<div
				style={{
					position: "absolute",
					left: `calc(${progress}% - 16px)`,
					top: -9,
					width: 32,
					height: 32,
					borderRadius: "50%",
					backgroundColor: "#FFD60A",
					border: "4px solid #fff",
				}}
			/>
		</div>
	);
};
