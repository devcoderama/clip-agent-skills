// CONTOH props untuk komposisi §5.6 — GANTI dengan naskah finalmu.
// Aturan yang sama dengan script.ts: tiap klaim punya sumber di
// sources.md; kata karaoke (`words`) dihasilkan dari audio TTS nyata
// via ../scripts/sync_words.py — timing di bawah ini CONTOH (0,35 dtk
// per kata, mulai dari awal scene) untuk render uji, BUKAN timing nyata.
import type {Word} from "../components/Karaoke";
import type {QuoteShortProps} from "../compositions/QuoteShort";
import type {RankingShortProps} from "../compositions/RankingShort";
import type {ReactionOverlayProps} from "../compositions/ReactionOverlay";
import type {StoryShortProps} from "../compositions/StoryShort";

// Timing contoh: kata ke-k mulai pace*k detik dari awal scene.
const sampleWords = (text: string, fact: number, startSec = 0, pace = 0.35): Word[] =>
	text.split(" ").map((word, k) => ({
		word,
		start: startSec + k * pace,
		end: startSec + (k + 1) * pace,
		fact,
	}));

export const QUOTE_SAMPLE: QuoteShortProps = {
	quote: "Ilmu yang tidak diamalkan ibarat pohon yang tidak berbuah.",
	author: "Pepatah Arab",
	source: "Pepatah Arab (peribahasa umum, domain publik)",
	keyword: "DIAMALKAN",
	accent: "#FFD60A",
	gradient: ["#1a1a2e", "#16213e"],
};

export const RANKING_SAMPLE: RankingShortProps = {
	title: "3 Hewan Paling Tahan Banting di Bumi",
	items: [
		{
			rank: 3,
			title: "Hiu Greenland",
			detail: "Hidup sampai 400 tahun — paling lama di antara hewan bertulang belakang.",
			bigNumber: "400 TAHUN",
			gradient: ["#0b2e4f", "#0e5c7c"],
		},
		{
			rank: 2,
			title: "Ubur-ubur abadi",
			detail: "Dewasanya bisa kembali menjadi polip muda — balik jadi bayi.",
			bigNumber: "BALIK JADI BAYI",
			gradient: ["#0b3d66", "#0e7c7b"],
		},
		{
			rank: 1,
			title: "Tardigrada",
			detail: "Bertahan 10 hari di luar angkasa dan di suhu ekstrem.",
			bigNumber: "10 HARI",
			gradient: ["#3d0b4f", "#7c0e3f"],
		},
	],
	ctaText: "Nomor 1 paling gila — tonton sampai habis.",
};

const STORY_TEXTS = [
	"Di tahun 1600-an, seekor hiu lahir di laut Arktik yang dingin.",
	"Hiu itu tumbuh sangat lambat, hanya satu sentimeter setiap tahun.",
	"Empat ratus tahun kemudian, hiu itu masih berenang — lebih tua dari negaramu.",
];

// Headline pendek per scene (tampil di layar); narasi lengkap hanya di karaoke.
const STORY_HEADLINES = [
	"Seekor hiu lahir di Arktik.",
	"Tumbuh satu sentimeter setahun.",
	"400 tahun kemudian, masih berenang.",
];

export const STORY_SAMPLE: StoryShortProps = {
	title: "KISAH HIU 400 TAHUN",
	scenes: [
		{
			chapter: "BABAK 1 • AWAL",
			text: STORY_HEADLINES[0],
			keyword: "1600-AN",
			gradient: ["#0b2e4f", "#0e5c7c"],
		},
		{
			chapter: "BABAK 2 • TUMBUH",
			text: STORY_HEADLINES[1],
			keyword: "LAMBAT",
			gradient: ["#0b3d66", "#0e7c7b"],
		},
		{
			chapter: "BABAK 3 • ABADI",
			text: STORY_HEADLINES[2],
			keyword: "400 TAHUN",
			gradient: ["#3d0b4f", "#7c0e3f"],
		},
	],
	words: STORY_TEXTS.flatMap((t, i) => sampleWords(t, i)),
	ctaText: "Fakta mana yang paling gila? Tulis di komentar.",
};

export const REACTION_SAMPLE: ReactionOverlayProps = {
	sourceLabel: "Hiu Greenland berumur 400 tahun — benarkah?",
	reactorName: "FAKTA UNIK",
	comment: "Ini gila — 400 tahun itu lebih tua dari Indonesia merdeka!",
	words: sampleWords(
		"Ini gila — 400 tahun itu lebih tua dari Indonesia merdeka!",
		0,
		0,
		0.8,
	),
	rating: 5,
	gradient: ["#0b3d66", "#0e7c7b"],
};
