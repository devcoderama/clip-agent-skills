import React from "react";
import {interpolate, useCurrentFrame} from "remotion";
import type {Fact} from "../data/script";
import {Karaoke, type Word} from "./Karaoke";

// Kartu fakta: latar gradien (PLACEHOLDER — ganti dengan foto asli
// berlisensi, satu gambar berbeda per scene; lihat ../SKILL.md §5.3),
// overlay angka besar, Ken Burns halus, karaoke di zona aman.
export const FactCard: React.FC<{
	fact: Fact;
	words: Word[];
	fps: number;
	durationInFrames: number;
}> = ({fact, words, fps, durationInFrames}) => {
	const frame = useCurrentFrame();
	// Ken Burns: zoom halus 1 -> 1.08 selama scene.
	const zoom = interpolate(frame, [0, durationInFrames], [1, 1.08]);

	return (
		<div
			style={{
				flex: 1,
				position: "relative",
				overflow: "hidden",
				background: `linear-gradient(160deg, ${fact.gradient[0]}, ${fact.gradient[1]})`,
				transform: `scale(${zoom})`,
			}}
		>
			<div
				style={{
					position: "absolute",
					top: 360,
					left: 0,
					right: 0,
					textAlign: "center",
					fontFamily: "Montserrat, 'Arial Black', sans-serif",
					fontWeight: 800,
					fontSize: 170,
					color: "rgba(255,255,255,0.92)",
					textShadow: "0 8px 0 rgba(0,0,0,0.45)",
					lineHeight: 1,
				}}
			>
				{fact.bigNumber}
			</div>
			<div
				style={{
					position: "absolute",
					top: 570,
					left: 0,
					right: 0,
					textAlign: "center",
					fontFamily: "Montserrat, 'Arial Black', sans-serif",
					fontWeight: 800,
					fontSize: 56,
					color: "#FFD60A",
					letterSpacing: 4,
				}}
			>
				{fact.bigLabel}
			</div>
			<div
				style={{
					position: "absolute",
					top: 210,
					left: 0,
					right: 0,
					display: "flex",
					justifyContent: "center",
				}}
			>
				<span
					style={{
						backgroundColor: "rgba(0,0,0,0.55)",
						color: "#fff",
						fontFamily: "Montserrat, 'Arial Black', sans-serif",
						fontWeight: 800,
						fontSize: 38,
						padding: "14px 30px",
						borderRadius: 999,
					}}
				>
					{fact.pill}
				</span>
			</div>
			{/* Karaoke: tepi bawah di zona aman cross-post (y<=1248). */}
			<div
				style={{
					position: "absolute",
					left: 0,
					right: 0,
					top: 980,
				}}
			>
				<Karaoke words={words} fps={fps} />
			</div>
		</div>
	);
};
