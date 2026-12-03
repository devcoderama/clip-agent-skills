import React from "react";
import {
	AbsoluteFill,
	interpolate,
	Sequence,
	useCurrentFrame,
} from "remotion";
import {KineticType} from "../components/KineticType";
import {ProgressBar} from "../components/ProgressBar";

// QuoteShort — satu kutipan kuat + atribusi, 10 detik (300f @30fps).
// Props/JSON: quote, author, source, keyword (kata yang dibesarkan),
// accent. Dipakai untuk Shorts kutipan/motivasi — BUKAN untuk mengutip
// orang tanpa sumber: `source` WAJIB diisi (lihat SKILL.md §5.2 +
// references/sources-template.md). Gambar latar = gradien placeholder;
// ganti dengan foto asli berlisensi per scene sebelum produksi.
const SLIDE_FRAMES = 9;
const FONT = "Montserrat, 'Arial Black', sans-serif";

export type QuoteShortProps = {
	quote: string;
	author: string;
	source: string;
	keyword: string;
	accent?: string;
	gradient?: [string, string];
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

export const QuoteShort: React.FC<QuoteShortProps> = ({
	quote,
	author,
	source,
	keyword,
	accent = "#FFD60A",
	gradient = ["#1a1a2e", "#16213e"],
}) => {
	return (
		<AbsoluteFill style={{backgroundColor: "#111"}}>
			<Sequence from={0} durationInFrames={300}>
				<SlideIn>
					<AbsoluteFill
						style={{
							background: `linear-gradient(160deg, ${gradient[0]}, ${gradient[1]})`,
						}}
					>
						<div
							style={{
								position: "absolute",
								top: 260,
								left: 0,
								right: 0,
								textAlign: "center",
								color: accent,
								fontFamily: FONT,
								fontWeight: 800,
								fontSize: 180,
								lineHeight: 0.5,
							}}
						>
							&ldquo;
						</div>
						<div
							style={{
								position: "absolute",
								top: 470,
								left: 0,
								right: 0,
								color: "#fff",
								fontFamily: FONT,
								fontWeight: 800,
								fontSize: 76,
								textAlign: "center",
								padding: "0 70px",
								lineHeight: 1.25,
								textShadow: "0 6px 0 rgba(0,0,0,0.5)",
							}}
						>
							{quote}
						</div>
						<KineticType
							words={[{text: keyword, color: accent, size: 110}]}
							top={1150}
						/>
						<div
							style={{
								position: "absolute",
								top: 1400,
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
									fontFamily: FONT,
									fontWeight: 800,
									fontSize: 44,
									padding: "16px 36px",
									borderRadius: 999,
								}}
							>
								— {author}
							</span>
						</div>
						<div
							style={{
								position: "absolute",
								top: 1540,
								left: 0,
								right: 0,
								color: "rgba(255,255,255,0.75)",
								fontFamily: FONT,
								fontWeight: 400,
								fontSize: 32,
								textAlign: "center",
								padding: "0 90px",
							}}
						>
							Sumber: {source}
						</div>
					</AbsoluteFill>
				</SlideIn>
			</Sequence>
			<ProgressBar />
		</AbsoluteFill>
	);
};
