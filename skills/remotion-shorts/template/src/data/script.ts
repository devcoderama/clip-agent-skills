// CONTOH naskah + data fakta — GANTI dengan naskah finalmu.
// Aturan: hook ≤3 detik, tiap fakta = 1 klaim + 1 bukti singkat,
// ending loop (lihat ../SKILL.md §5.1). Tiap fakta WAJIB punya sumber
// tepercaya yang dicatat di sources.md (lihat ../SKILL.md §5.2).

export type Fact = {
	pill: string;
	title: string;
	bigNumber: string;
	bigLabel: string;
	narration: string;
	gradient: [string, string];
};

export const HOOK_TEXT =
	"Tiga hewan ini tidak bisa mati seperti hewan lain.";

export const CTA_TEXT = "Fakta nomor 3 paling gila — tonton sampai habis.";

export const FACTS: Fact[] = [
	{
		pill: "FAKTA 1 • UBUR-UBUR ABADI",
		title: "Ubur-ubur yang balik jadi bayi",
		bigNumber: "ABADI",
		bigLabel: "BALIK JADI BAYI",
		narration:
			"Ubur-ubur abadi bisa mengubah tubuh dewasanya kembali menjadi polip muda.",
		gradient: ["#0b3d66", "#0e7c7b"],
	},
	{
		pill: "FAKTA 2 • TARDIGRADA",
		title: "Hewan paling kuat di bumi",
		bigNumber: "150°C",
		bigLabel: "TETAP HIDUP",
		narration:
			"Tardigrada bertahan di suhu ekstrem dan di ruang hampa luar angkasa.",
		gradient: ["#3d0b4f", "#7c0e3f"],
	},
	{
		pill: "FAKTA 3 • HIU GREENLAND",
		title: "Hiu yang lahir sebelum Indonesia merdeka",
		bigNumber: "400 TAHUN",
		bigLabel: "UMUR TERTUA",
		narration:
			"Hiu Greenland bisa hidup empat ratus tahun, paling lama di antara hewan bertulang belakang.",
		gradient: ["#0b2e4f", "#0e5c7c"],
	},
];
