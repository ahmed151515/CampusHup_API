export interface ProfileSectionItem {
  label: string;
  value: string;
}

export interface ProfileSection {
  section_title: string;
  items: ProfileSectionItem[];
}

export type RawProfilePayload = Record<string, unknown>;
