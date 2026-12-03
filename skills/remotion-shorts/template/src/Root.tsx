import React from "react";
import {Composition} from "remotion";
import {FactsShort} from "./compositions/FactsShort";
import {FACTS, HOOK_TEXT, CTA_TEXT} from "./data/script";
import words from "./data/words.json";

// Komposisi utama: 1080x1920, 30fps.
// Durasi total = hook 90f + 3 fakta x (intro 21f + isi 120f) + CTA 60f = 573f (~19,1 dtk).
// Sesuaikan dengan durasi audio TTS sebenarnya (ffprobe) bila naskah diganti.
export const RemotionRoot: React.FC = () => {
	return (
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
	);
};
