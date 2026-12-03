import React from "react";
import {
	AbsoluteFill,
	interpolate,
	Sequence,
	useCurrentFrame,
	useVideoConfig,
} from "remotion";
import type {Fact} from "../data/script";
import {FactCard} from "../components/FactCard";
import {IntroCard} from "../components/IntroCard";
import type {Word} from "../components/Karaoke";
import {ProgressBar} from "../components/ProgressBar";

// Durasi (frame @30fps): hook 90 (3 dtk) | intro fakta 21 (0,7 dtk) |
// isi fakta 120 (4 dtk) | CTA 60 (2 dtk).
const HOOK_FRAMES = 90;
const INTRO_FRAMES = 21;
const FACT_FRAMES = 120;
const CTA_FRAMES = 60;
const SLIDE_FRAMES = 9; // transisi slide 0,3 detik antar scene

export type FactsShortProps = {
	hookText: string;
	facts: Fact[];
	ctaText: string;
	words: Word[];
};

// Slide-in dari kanan selama 0,3 detik di awal tiap Sequence.
const SlideIn: React.FC<{children: React.ReactNode}> = ({children}) => {
	const frame = useCurrentFrame();
	const x = interpolate(frame, [0, SLIDE_FRAMES], [1080, 0], {
		extrapolateRight: "clamp",
	});
	return (
		<div style={{flex: 1, transform: `translateX(${x}px)`}}>{children}</div>
	);
};

export const FactsShort: React.FC<FactsShortProps> = ({
	hookText,
	facts,
	ctaText,
	words,
}) => {
	const {fps} = useVideoConfig();
	let cursor = HOOK_FRAMES;

	return (
		<AbsoluteFill style={{backgroundColor: "#111"}}>
			{/* NARASI (opsional): letakkan audio TTS di public/narasi.wav lalu
			    aktifkan baris di bawah ini. Sesuaikan durationInFrames di
			    Root.tsx dengan durasi audio sebenarnya (ffprobe). */}
			{/* <Audio src={staticFile("narasi.wav")} /> */}

			{/* HOOK — 3 detik pertama, teks besar + badge */}
			<Sequence from={0} durationInFrames={HOOK_FRAMES}>
				<SlideIn>
					<AbsoluteFill
						style={{
							background: "linear-gradient(160deg, #1a1a2e, #16213e)",
							display: "flex",
							flexDirection: "column",
							alignItems: "center",
							justifyContent: "center",
						}}
					>
						<div
							style={{
								backgroundColor: "#FFD60A",
								color: "#111",
								fontFamily: "Montserrat, 'Arial Black', sans-serif",
								fontWeight: 800,
								fontSize: 40,
								padding: "16px 32px",
								borderRadius: 999,
							}}
						>
							⚡ FAKTA UNIK
						</div>
						<div
							style={{
								marginTop: 48,
								color: "#fff",
								fontFamily: "Montserrat, 'Arial Black', sans-serif",
								fontWeight: 800,
								fontSize: 92,
								textAlign: "center",
								padding: "0 70px",
								lineHeight: 1.15,
								textShadow: "0 6px 0 rgba(0,0,0,0.5)",
							}}
						>
							{hookText}
						</div>
					</AbsoluteFill>
				</SlideIn>
			</Sequence>

			{/* FAKTA — tiap fakta: kartu intro 0,7 dtk + isi 4 dtk */}
			{facts.map((fact, i) => {
				const introFrom = cursor;
				const factFrom = cursor + INTRO_FRAMES;
				cursor += INTRO_FRAMES + FACT_FRAMES;
				const factWords = words.filter((w) => w.fact === i);
				return (
					<React.Fragment key={fact.pill}>
						<Sequence from={introFrom} durationInFrames={INTRO_FRAMES}>
							<SlideIn>
								<AbsoluteFill
									style={{
										background: `linear-gradient(160deg, ${fact.gradient[0]}, ${fact.gradient[1]})`,
										display: "flex",
									}}
								>
									<IntroCard fact={fact} />
								</AbsoluteFill>
							</SlideIn>
						</Sequence>
						<Sequence from={factFrom} durationInFrames={FACT_FRAMES}>
							<SlideIn>
								<AbsoluteFill style={{display: "flex"}}>
									<FactCard
										fact={fact}
										words={factWords}
										fps={fps}
										durationInFrames={FACT_FRAMES}
									/>
								</AbsoluteFill>
							</SlideIn>
						</Sequence>
					</React.Fragment>
				);
			})}

			{/* CTA — akhir, ajakan + ending loop */}
			<Sequence from={cursor} durationInFrames={CTA_FRAMES}>
				<SlideIn>
					<AbsoluteFill
						style={{
							background: "linear-gradient(160deg, #1a1a2e, #4a0e0e)",
							display: "flex",
							flexDirection: "column",
							alignItems: "center",
							justifyContent: "center",
						}}
					>
						<div
							style={{
								color: "#fff",
								fontFamily: "Montserrat, 'Arial Black', sans-serif",
								fontWeight: 800,
								fontSize: 72,
								textAlign: "center",
								padding: "0 80px",
								lineHeight: 1.2,
								textShadow: "0 6px 0 rgba(0,0,0,0.5)",
							}}
						>
							{ctaText}
						</div>
						<div
							style={{
								marginTop: 40,
								color: "#FFD60A",
								fontFamily: "Montserrat, 'Arial Black', sans-serif",
								fontWeight: 800,
								fontSize: 48,
							}}
						>
							FOLLOW UNTUK FAKTA BERIKUTNYA
						</div>
					</AbsoluteFill>
				</SlideIn>
			</Sequence>

			<ProgressBar />
		</AbsoluteFill>
	);
};
