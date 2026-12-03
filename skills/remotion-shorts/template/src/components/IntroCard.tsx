import React from "react";
import {spring, useCurrentFrame, useVideoConfig} from "remotion";
import type {Fact} from "../data/script";

// Kartu intro per fakta — tampil 0,7 detik (21 frame @30fps).
export const IntroCard: React.FC<{fact: Fact}> = ({fact}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const scale = spring({frame, fps, config: {damping: 12, stiffness: 120}});

	return (
		<div
			style={{
				flex: 1,
				display: "flex",
				flexDirection: "column",
				alignItems: "center",
				justifyContent: "center",
				transform: `scale(${scale})`,
			}}
		>
			<div
				style={{
					backgroundColor: "#FFD60A",
					color: "#111",
					fontFamily: "Montserrat, 'Arial Black', sans-serif",
					fontWeight: 800,
					fontSize: 44,
					padding: "18px 36px",
					borderRadius: 999,
				}}
			>
				{fact.pill}
			</div>
			<div
				style={{
					marginTop: 36,
					color: "#fff",
					fontFamily: "Montserrat, 'Arial Black', sans-serif",
					fontWeight: 800,
					fontSize: 84,
					textAlign: "center",
					padding: "0 80px",
					lineHeight: 1.1,
					textShadow: "0 6px 0 rgba(0,0,0,0.5)",
				}}
			>
				{fact.title}
			</div>
		</div>
	);
};
