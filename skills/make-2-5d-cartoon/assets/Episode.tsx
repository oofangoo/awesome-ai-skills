// Remotion composition: finished picture + captions + voice + sounds whose peak lands on a frame.
// Put picture.mp4, voice.wav and the sound files in public/. Put episode.json and captions.json beside this file.
// Needs: npx remotion add @remotion/media @remotion/google-fonts
import { Audio, Video } from "@remotion/media";
import { loadFont } from "@remotion/google-fonts/Montserrat";
import { AbsoluteFill, Composition, Easing, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import captions from "./captions.json";
import episode from "./episode.json";

const { fontFamily } = loadFont("normal", { weights: ["900"], subsets: ["latin"] }); // pick a font that covers your language

const Caption: React.FC<{ text: string; pop: boolean }> = ({ text, pop }) => {
  const f = useCurrentFrame();
  const scale = pop
    ? interpolate(f, [0, 3, 7], [0.86, 1.14, 1.06], { extrapolateRight: "clamp", easing: Easing.out(Easing.quad) })
    : 1;
  return (
    <div
      style={{
        position: "absolute", top: episode.captionTop, left: 60, right: 60, textAlign: "center",
        fontFamily, fontWeight: 900, fontSize: 104, lineHeight: 1.05, letterSpacing: -2,
        color: "white", WebkitTextStroke: "20px #17100d", paintOrder: "stroke fill",
        transform: `scale(${scale})`,
      }}
    >
      {text}
    </div>
  );
};

type HitProps = { src: string; at: number; peak: number; volume: number; frames: number };

// at = frame of the physical event; peak = seconds into the file where it is loudest (scripts/peaks.sh)
const Hit: React.FC<HitProps> = ({ src, at, peak, volume, frames }) => {
  const { fps } = useVideoConfig();
  return (
    <Sequence from={at - Math.round(peak * fps)} durationInFrames={frames} layout="none">
      <Audio
        src={staticFile(src)}
        volume={(f) => volume * interpolate(f, [frames * 0.4, frames], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}
      />
    </Sequence>
  );
};

export const Episode: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "black" }}>
    <Video src={staticFile("picture.mp4")} muted style={{ width: "100%", height: "100%" }} />
    {captions.map((c) => (
      <Sequence key={c.start} from={c.start} durationInFrames={c.end - c.start} layout="none">
        <Caption text={c.text} pop={c.pop} />
      </Sequence>
    ))}
    <Audio src={staticFile("voice.wav")} />
    {episode.roomTone ? <Audio src={staticFile(episode.roomTone)} volume={0.1} /> : null}
    {episode.hits.map((h) => (
      <Hit key={`${h.src}-${h.at}`} {...h} />
    ))}
  </AbsoluteFill>
);

export const Root: React.FC = () => (
  <Composition id="Episode" component={Episode} durationInFrames={episode.frames} fps={episode.fps} width={1080} height={1920} />
);
