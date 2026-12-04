import React from "react";
import {Composition} from "remotion";
import {FactsShort} from "./compositions/FactsShort";
import {QuoteShort} from "./compositions/QuoteShort";
import {RankingShort} from "./compositions/RankingShort";
import {StoryShort} from "./compositions/StoryShort";
import {ReactionOverlay} from "./compositions/ReactionOverlay";
import {FACTS, HOOK_TEXT, CTA_TEXT} from "./data/script";
import {
	QUOTE_SAMPLE,
	RANKING_SAMPLE,
	STORY_SAMPLE,
	REACTION_SAMPLE,
} from "./data/formats";
import words from "./data/words.json";

// Komposisi utama: 1080x1920, 30fps.
// Durasi total = hook 90f + 3 fakta x (intro 21f + isi 120f) + CTA 60f = 573f (~19,1 dtk).
// Sesuaikan dengan durasi audio TTS sebenarnya (ffprobe) bila naskah diganti.
// Komposisi §5.6 (durasi = struktur di file komposisinya):
// QuoteShort 300f (10 dtk) | RankingShort 60 + 3x120 + 60 = 480f (16 dtk) |
// StoryShort 3x150 + 60 = 510f (17 dtk) | ReactionOverlay 300f (10 dtk).
export const RemotionRoot: React.FC = () => {
	return (
		<>
			<Composition
				id="FactsShort"
				component={FactsShort}
				durationInFrames={573}
				fps={30}
				width={1080}
				height={1920}
				defaultProps={{
					hookText: HOOK_TEXT,
					facts: FACTS,
					ctaText: CTA_TEXT,
					words: words.words,
				}}
			/>
			<Composition
				id="QuoteShort"
				component={QuoteShort}
				durationInFrames={300}
				fps={30}
				width={1080}
				height={1920}
				defaultProps={QUOTE_SAMPLE}
			/>
			<Composition
				id="RankingShort"
				component={RankingShort}
				durationInFrames={480}
				fps={30}
				width={1080}
				height={1920}
				defaultProps={RANKING_SAMPLE}
			/>
			<Composition
				id="StoryShort"
				component={StoryShort}
				durationInFrames={510}
				fps={30}
				width={1080}
				height={1920}
				defaultProps={STORY_SAMPLE}
			/>
			<Composition
				id="ReactionOverlay"
				component={ReactionOverlay}
				durationInFrames={300}
				fps={30}
				width={1080}
				height={1920}
				defaultProps={REACTION_SAMPLE}
			/>
		</>
	);
};
