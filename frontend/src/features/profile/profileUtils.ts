import type { ProfileSection, ProfileSectionItem, RawProfilePayload } from './types';

function humanize(key: string): string {
  const upperCaseMatches: Record<string, string> = {
    college_id: 'College ID',
    gpa: 'GPA',
    id: 'ID',
    email: 'Email',
  };

  if (upperCaseMatches[key.toLowerCase()]) {
    return upperCaseMatches[key.toLowerCase()];
  }

  return key
    .split('_')
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ');
}

export function buildProfileSections(payload: RawProfilePayload): ProfileSection[] {
  const sections: ProfileSection[] = [];
  const basicInfoItems: ProfileSectionItem[] = [];

  Object.entries(payload).forEach(([key, value]) => {
    if (value === null || value === undefined) return;

    if (typeof value === 'object' && !Array.isArray(value)) {
      const nestedItems: ProfileSectionItem[] = [];
      Object.entries(value as Record<string, unknown>).forEach(([nestedKey, nestedValue]) => {
        if (nestedValue === null || nestedValue === undefined) return;
        if (typeof nestedValue !== 'object') {
          nestedItems.push({
            label: humanize(nestedKey),
            value: String(nestedValue),
          });
        }
      });
      if (nestedItems.length > 0) {
        sections.push({
          section_title: humanize(key),
          items: nestedItems,
        });
      }
    } else if (typeof value !== 'object') {
      basicInfoItems.push({
        label: humanize(key),
        value: String(value),
      });
    }
  });

  if (basicInfoItems.length > 0) {
    sections.unshift({
      section_title: 'Basic Info',
      items: basicInfoItems,
    });
  }

  return sections;
}
