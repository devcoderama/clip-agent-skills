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

// StoryShort — narasi cerita 3 babak + ilustrasi, 150f per scene +
// 60f CTA (@30fps). Props/JSON: title, scenes[] (chapter, text,
// keyword, gradient), words (karaoke, `fact` = indeks scene), ctaText.
// Aturan scene §5.3 berlaku penuh: tiap scene memakai ilustrasi/foto
// yang benar-benar berbeda (gradien di sini placeholder — ganti dengan
// foto asli berlisensi). Narasi = kalimat sendiri + fakta terverifikasi;
// jangan membacakan ulang teks orang lain tanpa nilai tambah (§12).
const SCENE_FRAMES = 150;
const CTA_FRAMES = 60;
const SLIDE_FRAMES = 9;
const FONT = "Montserrat, 'Arial Black', sans-serif";

export type StoryScene = {
	chapter: string;
	/** Headline pendek di layar (1–2 baris). Narasi LENGKAP hanya di
	    karaoke (`words`) — jangan isi `text` dengan kalimat narasi
	    penuh, nanti tampil dua kali (headline + karaoke). */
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
								{/* BlurFocus: children = latar SAJA (ikut blur);
								    teks scene di overlay absolut di luarnya
								    supaya tetap tajam. */}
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
