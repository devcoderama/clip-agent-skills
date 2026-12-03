import React from "react";
import {interpolate, spring, useCurrentFrame, useVideoConfig} from "remotion";

// (d) Overlay grafik — notifikasi, ikon, panah, pin, vinyl berputar.
// Ikon digambar sebagai SVG inline (bukan emoji teks) supaya tampil sama
// di render headless — drawtext/emoji berwarna tidak bisa diandalkan di
// ffmpeg, dan emoji sistem bisa jadi kotak di Chromium headless.
// Maks 1-2 overlay per scene; hilang setelah 1-2 detik (lihat teknik-d.md).
//
// Contoh pakai [teruji — render contoh 4 Des 2026, lihat laporan §5.3]:
//   <OverlayGraphic kind="heart" x={820} y={420} label="+1.2K" />
//   <OverlayGraphic kind="pin" x={140} y={700} label="Jakarta" />
//   <OverlayGraphic kind="vinyl" x={390} y={800} size={300} spin />

export type OverlayKind =
	| "heart"
	| "pin"
	| "arrow"
	| "magnifier"
	| "cube"
	| "vinyl"
	| "check";

const HeartIcon: React.FC<{size: number; color: string}> = ({size, color}) => (
	<svg width={size} height={size} viewBox="0 0 24 24" fill={color}>
		<path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z" />
	</svg>
);

const PinIcon: React.FC<{size: number; color: string}> = ({size, color}) => (
	<svg width={size} height={size} viewBox="0 0 24 24" fill={color}>
		<path d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z" />
	</svg>
);

const ArrowIcon: React.FC<{size: number; color: string}> = ({size, color}) => (
	<svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={3} strokeLinecap="round" strokeLinejoin="round">
		<path d="M4 12h14M13 6l6 6-6 6" />
	</svg>
);

const MagnifierIcon: React.FC<{size: number; color: string}> = ({size, color}) => (
	<svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={3} strokeLinecap="round">
		<circle cx="10.5" cy="10.5" r="6.5" />
		<path d="M15.5 15.5 21 21" />
	</svg>
);

const CubeIcon: React.FC<{size: number; color: string}> = ({size, color}) => (
	<svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={2.5} strokeLinejoin="round">
		<path d="M12 2 21 7v10l-9 5-9-5V7l9-5z" />
		<path d="M12 22V12M3 7l9 5 9-5" />
	</svg>
);

const CheckIcon: React.FC<{size: number; color: string}> = ({size, color}) => (
	<svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={4} strokeLinecap="round" strokeLinejoin="round">
		<path d="M4 12.5 9.5 18 20 6.5" />
	</svg>
);

const ICONS: Record<Exclude<OverlayKind, "vinyl">, React.FC<{size: number; color: string}>> = {
	heart: HeartIcon,
	pin: PinIcon,
	arrow: ArrowIcon,
	magnifier: MagnifierIcon,
	cube: CubeIcon,
	check: CheckIcon,
};

export const OverlayGraphic: React.FC<{
	kind: OverlayKind;
	/** Posisi kiri (px, frame 1080x1920). Default 840. */
	x?: number;
	/** Posisi atas (px). Default 420. */
	y?: number;
	/** Ukuran ikon (px). Default 120. */
	size?: number;
	/** Warna ikon. Default #FF3B30 (hati) / putih. */
	color?: string;
	/** Label kecil di bawah ikon (mis. "+1.2K", "Jakarta"). */
	label?: string;
	/** Vinyl: putar terus (rotate frame*2). Default false. */
	spin?: boolean;
	/** Goyang melayang sinus (naik-turun). Default true. */
	float?: boolean;
	/** Durasi tampil (frame). Default 60 (2 dtk @30fps). */
	durationInFrames?: number;
}> = ({
	kind,
	x = 840,
	y = 420,
	size = 120,
	color,
	label,
	spin = false,
	float = true,
	durationInFrames = 60,
}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const scale = spring({frame, fps, config: {damping: 11, stiffness: 170}});
	const floatY = float ? Math.sin(frame * 0.12) * 8 : 0;
	const rotate = spin ? frame * 2 : Math.sin(frame * 0.2) * 3;
	const opacity = interpolate(
		frame,
		[0, durationInFrames - 8, durationInFrames],
		[1, 1, 0],
		{extrapolateLeft: "clamp", extrapolateRight: "clamp"},
	);
	const iconColor = color ?? (kind === "heart" ? "#FF3B30" : "#FFFFFF");

	return (
		<div
			style={{
				position: "absolute",
				left: x,
				top: y + floatY,
				display: "flex",
				flexDirection: "column",
				alignItems: "center",
				gap: 8,
				transform: `scale(${scale}) rotate(${rotate}deg)`,
				opacity,
				filter: "drop-shadow(0 6px 12px rgba(0,0,0,0.45))",
			}}
		>
			{kind === "vinyl" ? (
				<div
					style={{
						width: size,
						height: size,
						borderRadius: "50%",
						background:
							"radial-gradient(circle, #222 0 18%, #111 18% 60%, #333 60% 62%, #111 62% 100%)",
						border: "4px solid #444",
						display: "flex",
						alignItems: "center",
						justifyContent: "center",
					}}
				>
					<div
						style={{
							width: size * 0.32,
							height: size * 0.32,
							borderRadius: "50%",
							backgroundColor: "#FFD60A",
						}}
					/>
				</div>
			) : (
				React.createElement(ICONS[kind], {size, color: iconColor})
			)}
			{label ? (
				<span
					style={{
						backgroundColor: "rgba(0,0,0,0.8)",
						color: "#fff",
						fontFamily: "Montserrat, 'Arial Black', sans-serif",
						fontWeight: 800,
						fontSize: 34,
						padding: "8px 20px",
						borderRadius: 999,
						whiteSpace: "nowrap",
					}}
				>
					{label}
				</span>
			) : null}
		</div>
	);
};
