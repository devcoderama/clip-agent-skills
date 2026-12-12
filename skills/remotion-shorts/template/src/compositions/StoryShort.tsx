import React from "react";
import {
	AbsoluteFill,
	interpolate,
	Sequence,
	useCurrentFrame,
} from "remotion";
import {BlurFocus} from "../components/BlurFocus";
import {Karaoke, type Word} from "../components/Karaoke";
import {PillCaption} from "../components/PillCaption";
import {ProgressBar} from "../components/ProgressBar";

// StoryShort — 3-act story narration + illustration, 150f per scene +
// 60f CTA (@30fps). Props/JSON: title, scenes[] (chapter, text,
// keyword, gradient), words (karaoke, `fact` = scene index), ctaText.
// Scene rule §5.3 applies in full: each scene uses a genuinely
// different illustration/photo (gradient here is a placeholder —
// replace with a real licensed photo). Narration = your own sentences
// + verified facts; never re-read someone else's text without added
// value (§12).
const SCENE_FRAMES = 150;
const CTA_FRAMES = 60;
const SLIDE_FRAMES = 9;
const FONT = "Montserrat, 'Arial Black', sans-serif";

export type StoryScene = {
	chapter: string;
	/** Short on-screen headline (1-2 lines). FULL narration only in
	    the karaoke (`words`) — do not put full narration sentences in
	    `text`, or it shows twice (headline + karaoke). */
	text: string;
	keyword: string;
	gradient: [string, string];
};

export type StoryShortProps = {
	title: string;
	scenes: StoryScene[];
	words: Word[];
	ctaText: string;
};

const SlideIn: React.FC<{children: React.ReactNode}> = ({children}) => {
	const frame = useCurrentFrame();
	const x = interpolate(frame, [0, SLIDE_FRAMES], [1080, 0], {
		extrapolateRight: "clamp",
	});
	return (
		<div style={{flex: 1, transform: `translateX(${x}px)`}}>{children}</div>
	);
};

export const StoryShort: React.FC<StoryShortProps> = ({
	title,
	scenes,
	words,
	ctaText,
}) => {
	let cursor = 0;
	return (
		<AbsoluteFill style={{backgroundColor: "#111"}}>
			{scenes.map((scene, i) => {
				const from = cursor;
				cursor += SCENE_FRAMES;
				const sceneWords = words.filter((w) => w.fact === i);
				return (
					<Sequence key={scene.chapter} from={from} durationInFrames={SCENE_FRAMES}>
						<SlideIn>
							<AbsoluteFill style={{display: "flex"}}>
								{/* BlurFocus: children = background ONLY (gets blurred);
								    scene text in an absolute overlay outside it
								    so it stays sharp. */}
								<BlurFocus keyword={scene.keyword} keywordSize={120} top={560}>
									<div
										style={{
											flex: 1,
											background: `linear-gradient(160deg, ${scene.gradient[0]}, ${scene.gradient[1]})`,
										}}
									/>
								</BlurFocus>
								<div
									style={{
										position: "absolute",
										top: 700,
										left: 0,
										right: 0,
										display: "flex",
										flexDirection: "column",
										alignItems: "center",
									}}
								>
									{i === 0 ? (
										<div
											style={{
												color: "#FFD60A",
												fontFamily: FONT,
												fontWeight: 800,
												fontSize: 40,
												letterSpacing: 4,
												marginBottom: 24,
											}}
										>
											{title}
										</div>
									) : null}
									<div
										style={{
											color: "#fff",
											fontFamily: FONT,
											fontWeight: 800,
											fontSize: 64,
											textAlign: "center",
											padding: "0 70px",
											lineHeight: 1.3,
											textShadow: "0 6px 0 rgba(0,0,0,0.5)",
										}}
									>
										{scene.text}
									</div>
								</div>
								<div
									style={{
										position: "absolute",
										top: 0,
										left: 0,
										right: 0,
										display: "flex",
										justifyContent: "center",
									}}
								>
									<PillCaption text={scene.chapter} top={180} durationInFrames={150} />
								</div>
								<div
									style={{
										position: "absolute",
										left: 0,
										right: 0,
										top: 980,
									}}
								>
									<Karaoke words={sceneWords} fps={30} />
								</div>
							</AbsoluteFill>
						</SlideIn>
					</Sequence>
				);
			})}
			<Sequence from={cursor} durationInFrames={CTA_FRAMES}>
				<SlideIn>
					<AbsoluteFill
						style={{
							background: "linear-gradient(160deg, #1a1a2e, #4a0e0e)",
							display: "flex",
							alignItems: "center",
							justifyContent: "center",
						}}
					>
						<div
							style={{
								color: "#fff",
								fontFamily: FONT,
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
					</AbsoluteFill>
				</SlideIn>
			</Sequence>
			<ProgressBar />
		</AbsoluteFill>
	);
};
