import React from "react";
import {
	AbsoluteFill,
	interpolate,
	Sequence,
	useCurrentFrame,
} from "remotion";
import {Karaoke, type Word} from "../components/Karaoke";
import {OverlayGraphic} from "../components/OverlayGraphic";
import {ProgressBar} from "../components/ProgressBar";

// ReactionOverlay — commented reaction over a source clip, 10 seconds
// (300f @30fps). Props/JSON: sourceLabel (title of the reacted-to clip),
// reactorName, comment (reaction text), words (comment karaoke),
// rating (1-5). Top panel = PLACEHOLDER source clip (gradient + label);
// replace with licensed footage / your own clip before production.
// Originality RULE (YouTube "inauthentic", RESEARCH §1.3): a reaction
// ONLY passes if the voice/text commentary adds real context/critique —
// a mostly non-verbal reaction without commentary = monetization BANNED.
// So `comment` + `words` are REQUIRED; never render a silent reaction.
const SLIDE_FRAMES = 9;
const FONT = "Montserrat, 'Arial Black', sans-serif";

export type ReactionOverlayProps = {
	sourceLabel: string;
	reactorName: string;
	comment: string;
	words: Word[];
	rating: number;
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

export const ReactionOverlay: React.FC<ReactionOverlayProps> = ({
	sourceLabel,
	reactorName,
	comment,
	words,
	rating,
	gradient = ["#0b3d66", "#0e7c7b"],
}) => {
	const stars = "★".repeat(Math.max(1, Math.min(5, rating)));
	return (
		<AbsoluteFill style={{backgroundColor: "#111"}}>
			<Sequence from={0} durationInFrames={300}>
				<SlideIn>
					<AbsoluteFill
						style={{
							background: `linear-gradient(160deg, ${gradient[0]}, ${gradient[1]})`,
						}}
					>
						{/* Source clip panel (top, 55%) */}
						<div
							style={{
								position: "absolute",
								top: 0,
								left: 0,
								right: 0,
								height: 1056,
								display: "flex",
								flexDirection: "column",
								alignItems: "center",
								justifyContent: "center",
								background: "rgba(0,0,0,0.25)",
								borderBottom: "6px solid #FFD60A",
							}}
						>
							<div
								style={{
									backgroundColor: "#FF3B30",
									color: "#fff",
									fontFamily: FONT,
									fontWeight: 800,
									fontSize: 36,
									padding: "12px 28px",
									borderRadius: 999,
								}}
							>
								SOURCE CLIP
							</div>
							<div
								style={{
									marginTop: 32,
									color: "#fff",
									fontFamily: FONT,
									fontWeight: 800,
									fontSize: 64,
									textAlign: "center",
									padding: "0 80px",
									lineHeight: 1.2,
									textShadow: "0 6px 0 rgba(0,0,0,0.5)",
								}}
							>
								{sourceLabel}
							</div>
						</div>
						<OverlayGraphic kind="heart" x={880} y={180} label="+1.2K" />
						{/* Reaction panel (bottom, 45%) */}
						<div
							style={{
								position: "absolute",
								top: 1056,
								left: 0,
								right: 0,
								bottom: 0,
								background: "rgba(0,0,0,0.72)",
								display: "flex",
								flexDirection: "column",
								alignItems: "center",
								paddingTop: 48,
							}}
						>
							<div
								style={{
									display: "flex",
									alignItems: "center",
									gap: 24,
								}}
							>
								<span
									style={{
										backgroundColor: "#FFD60A",
										color: "#111",
										fontFamily: FONT,
										fontWeight: 800,
										fontSize: 40,
										padding: "12px 28px",
										borderRadius: 999,
									}}
								>
									{reactorName}
								</span>
								<span
									style={{
										color: "#FFD60A",
										fontSize: 48,
										letterSpacing: 4,
									}}
								>
									{stars}
								</span>
							</div>
						</div>
						{/* Reaction comment = karaoke (chunks of ≤5 words), outside
						    the bottom panel so `top` is measured from the frame
						    (not the panel) — the static `comment` text
						    is NOT rendered twice. */}
						<div
							style={{
								position: "absolute",
								left: 0,
								right: 0,
								top: 1330,
							}}
						>
							<Karaoke words={words} fps={30} />
						</div>
					</AbsoluteFill>
				</SlideIn>
			</Sequence>
			<ProgressBar />
		</AbsoluteFill>
	);
};
