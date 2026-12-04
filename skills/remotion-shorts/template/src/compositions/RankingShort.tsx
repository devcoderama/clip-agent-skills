import React from "react";
import {
	AbsoluteFill,
	interpolate,
	Sequence,
	useCurrentFrame,
} from "remotion";
import {TiltCard} from "../components/TiltCard";
import {ProgressBar} from "../components/ProgressBar";

// RankingShort — daftar peringkat top-N, 60f header + 120f per item +
// 60f CTA (@30fps). Props/JSON: title, items[] (rank, title, detail,
// bigNumber, gradient), ctaText. Urutan tampil: dari peringkat TERBAWAH
// ke #1 (open loop — #1 terakhir). Tiap item WAJIB punya bukti singkat
// di `detail` (angka/nama/tahun) + sumber di sources.md; peringkat tanpa
// kriteria yang jelas = klaim yang tidak bisa diverifikasi (SKILL.md §5.2).
const HEADER_FRAMES = 60;
const ITEM_FRAMES = 120;
const CTA_FRAMES = 60;
const SLIDE_FRAMES = 9;
const FONT = "Montserrat, 'Arial Black', sans-serif";

export type RankingItem = {
	rank: number;
	title: string;
	detail: string;
	bigNumber: string;
	gradient: [string, string];
};

export type RankingShortProps = {
	title: string;
	items: RankingItem[];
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

export const RankingShort: React.FC<RankingShortProps> = ({
	title,
	items,
	ctaText,
}) => {
	let cursor = HEADER_FRAMES;
	return (
		<AbsoluteFill style={{backgroundColor: "#111"}}>
			<Sequence from={0} durationInFrames={HEADER_FRAMES}>
				<SlideIn>
					<AbsoluteFill
						style={{
							background: "linear-gradient(160deg, #1a1a2e, #16213e)",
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
								fontSize: 88,
								textAlign: "center",
								padding: "0 70px",
								lineHeight: 1.15,
								textShadow: "0 6px 0 rgba(0,0,0,0.5)",
							}}
						>
							{title}
						</div>
					</AbsoluteFill>
				</SlideIn>
			</Sequence>
			{items.map((item) => {
				const from = cursor;
				cursor += ITEM_FRAMES;
				return (
					<Sequence key={item.rank} from={from} durationInFrames={ITEM_FRAMES}>
						<SlideIn>
							<AbsoluteFill style={{display: "flex"}}>
								<TiltCard
									background={`linear-gradient(160deg, ${item.gradient[0]}, ${item.gradient[1]})`}
									label={`PERINGKAT #${item.rank}`}
									rotateY={item.rank === 1 ? -6 : -12}
								>
									<div
										style={{
											flex: 1,
											display: "flex",
											flexDirection: "column",
											alignItems: "center",
											justifyContent: "center",
											padding: "0 60px",
										}}
									>
										<div
											style={{
												color: "rgba(255,255,255,0.92)",
												fontFamily: FONT,
												fontWeight: 800,
												fontSize: 200,
												lineHeight: 1,
												textShadow: "0 8px 0 rgba(0,0,0,0.45)",
											}}
										>
											#{item.rank}
										</div>
										<div
											style={{
												marginTop: 24,
												color: "#FFD60A",
												fontFamily: FONT,
												fontWeight: 800,
												fontSize: 64,
												textAlign: "center",
												lineHeight: 1.15,
											}}
										>
											{item.bigNumber}
										</div>
										<div
											style={{
												marginTop: 20,
												color: "#fff",
												fontFamily: FONT,
												fontWeight: 800,
												fontSize: 56,
												textAlign: "center",
												lineHeight: 1.2,
											}}
										>
											{item.title}
										</div>
										<div
											style={{
												marginTop: 20,
												color: "rgba(255,255,255,0.85)",
												fontFamily: FONT,
												fontWeight: 400,
												fontSize: 38,
												textAlign: "center",
												lineHeight: 1.3,
											}}
										>
											{item.detail}
										</div>
									</div>
								</TiltCard>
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
							flexDirection: "column",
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
