import {Config} from "@remotion/cli/config";

// Render config for the Remotion Shorts template.
// Note: `Config.setChromiumOpenGl` does NOT exist in Remotion 4.0.548 — do not use it.
Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
