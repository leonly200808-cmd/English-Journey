import { useState } from "react";

export type StoryGender = "male" | "female";
export type OpeningAnimationEntry = "first-run" | "replay";

type OpeningAnimationPlayerProps = {
  gender: StoryGender;
  entry: OpeningAnimationEntry;
  src?: string | null;
  poster?: string | null;
  onComplete: () => void;
  onExit?: () => void;
};

const characterByGender: Record<StoryGender, { protagonist: "Leon" | "Emma"; teacher: "Leon" | "Emma" }> = {
  male: { protagonist: "Leon", teacher: "Emma" },
  female: { protagonist: "Emma", teacher: "Leon" },
};

/**
 * Full-screen, portrait-first player for the approved opening animation.
 * Playback completion is driven only by the media element's ended event.
 * No timer or placeholder auto-completion is used.
 */
export default function OpeningAnimationPlayer({
  gender,
  entry,
  src,
  poster,
  onComplete,
  onExit,
}: OpeningAnimationPlayerProps) {
  const [mediaError, setMediaError] = useState(false);
  const characters = characterByGender[gender];

  if (!src || mediaError) {
    return (
      <main className="opening-animation-shell" aria-label="开屏动画">
        <section className="opening-animation-unavailable">
          <p className="eyebrow">ENGLISH JOURNEY</p>
          <h1>开屏动画素材准备中</h1>
          <p>
            {characters.protagonist} 将作为故事主角，{characters.teacher} 将担任英语老师。
            正式动画素材接入后，这里会自动播放完整的竖屏开场。
          </p>
          <p className="opening-animation-hint">
            {entry === "first-run" ? "首次设置已保存。" : "这是开屏动画预览入口。"}
            {mediaError ? " 当前素材暂时无法播放。" : " 目前还没有可播放的正式动画文件。"}
          </p>
          {onExit && (
            <button className="primary-button" type="button" onClick={onExit}>
              返回首页
            </button>
          )}
        </section>
      </main>
    );
  }

  return (
    <main className="opening-animation-shell" aria-label="English Journey 开屏动画">
      <video
        key={gender}
        className="opening-animation-video"
        src={src}
        poster={poster ?? undefined}
        autoPlay
        playsInline
        preload="auto"
        controls={false}
        disablePictureInPicture
        onEnded={onComplete}
        onError={() => setMediaError(true)}
        aria-label={`${characters.protagonist} 的开屏动画`}
      />
    </main>
  );
}
