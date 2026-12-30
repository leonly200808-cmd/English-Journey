import type { StoryGender } from "../components/OpeningAnimationPlayer";

export type OpeningAnimationVariant = {
  gender: StoryGender;
  protagonist: "Leon" | "Emma";
  teacher: "Leon" | "Emma";
  videoSrc: string | null;
  posterSrc: string | null;
};

const variants: Record<StoryGender, OpeningAnimationVariant> = {
  male: {
    gender: "male",
    protagonist: "Leon",
    teacher: "Emma",
    videoSrc: null,
    posterSrc: null,
  },
  female: {
    gender: "female",
    protagonist: "Emma",
    teacher: "Leon",
    videoSrc: null,
    posterSrc: null,
  },
};

export function getOpeningAnimationVariant(gender: StoryGender): OpeningAnimationVariant {
  return variants[gender];
}
