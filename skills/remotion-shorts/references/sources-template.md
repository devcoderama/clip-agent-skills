# `sources.md` Template — REQUIRED per video (Remotion Shorts)

> Copy this file as `sources.md` into each video's working folder, fill
> every section, and do NOT render final until fully filled.
> Rules: `../SKILL.md` §5.2 + `../../references/policies.md` §4.

## Template (blank)

```markdown
# Sources — <Video title> (<date>)

## Facts
| # | Claim in script | Trusted source (URL) | Verified |
|---|---|---|---|
| 1 | ... | ... | ... |

## Images (one row per scene — images must DIFFER per scene, §5.3)
| Scene | File | Source (page URL) | License | Attribution |
|---|---|---|---|---|
| Hook | ... | ... | ... | ... |

## Audio
| Role | File | Source (page URL) | License | Attribution |
|---|---|---|---|---|
| TTS narration | ... | ElevenLabs / Piper (draft) / Google Cloud TTS | ... | ... |
| Background music | ... | ... | ... | ... |

## Notes
- Narration uses TTS (not recorded human voice): <yes, ElevenLabs voice ...>.
- AI images: NONE / present in scene ... (if present: do NOT use).
```

## Image-sourcing rules

- **Real photo ≠ free to use.** Journalistic / museum / archive photos
  still have copyright holders — check the license BEFORE use and keep
  the evidence in the table above. Image without a clear license =
  **do not use**.
- Generally safe sources (check PER FILE, not per site):
  Wikimedia Commons (note each file's license + attribution),
  Unsplash/Pexels/Pixabay (read each site's terms), museum/institution
  archives stating public domain/CC.
- **NEVER:** AI images; watermarked source images; the same photo in
  two consecutive scenes (re-zoom/re-tint); screenshots of others'
  videos without transformation + attribution.
- If the license requires attribution (e.g. CC BY): write creator name +
  link + license in `sources.md` AND in the video description.

## Filled example (video "3 Sifat Gen Z", 3 Dec 2026)

```markdown
# Sources — 3 Sifat Gen Z yang Bikin Orang Tua Bingung (2026-12-03)

## Facts
| # | Claim in script | Trusted source (URL) | Verified |
|---|---|---|---|
| 1 | 70% anak muda lebih milih chat daripada telepon; seperempat tidak pernah angkat telepon | Survei Uswitch 2024 (2.000 orang usia 18–34), via Psychology Today / BBC | 2026-12-03 |
| 2 | Emoji 💀 menggantikan 😂 sebagai tanda ketawa di Gen Z | Emojipedia (Jeremy Burge, Jan 2021); CNN; The Guardian | 2026-12-03 |
| 3 | 76% Gen Z mempercepat konten video | Studi Sky Broadband (Nov 2026, 2.000 dewasa) | 2026-12-03 |

## Images
| Scene | File | Source (page URL) | License | Attribution |
|---|---|---|---|---|
| Hook | genz-phone.jpg | <photo page URL> | <file license> | <if required> |

## Audio
| Role | File | Source (page URL) | License | Attribution |
|---|---|---|---|---|
| TTS narration | narasi-genz-elevenlabs.mp3 | ElevenLabs, voice Senandika (custom) | Lisensi komersial paket berbayar | — |
| Background music | — | — | — | — |

## Notes
- Narasi memakai TTS: ya, ElevenLabs voice Senandika.
- Gambar AI: TIDAK ADA.
```

(Note: the image row in the example above uses placeholders
`<photo page URL>` / `<file license>` — fill in the real URL + license
of the file actually used before the final render.)
