import {Config} from "@remotion/cli/config";

// Konfigurasi render template Remotion Shorts.
// Catatan: `Config.setChromiumOpenGl` TIDAK ADA di Remotion 4.0.548 — jangan pakai.
Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
