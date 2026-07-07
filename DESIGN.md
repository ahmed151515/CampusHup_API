---
name: CampusHub
description: A centralized university management platform.
colors:
  primary: "#006D77"
  primary-dark: "#004D54"
  primary-light: "#83C5BE"
  accent: "#14B8A6"
  accent-light: "#9ADDE3"
  neutral-bg: "#F8FAFB"
  neutral-surface: "#FFFFFF"
  neutral-surface-variant: "#F0F4F8"
  text-primary: "#1C2B33"
  text-secondary: "#6B7280"
  success: "#2E7D32"
  error: "#E57373"
  divider: "#E5E7EB"
typography:
  display:
    fontFamily: "Inter, sans-serif"
    fontWeight: 700
  body:
    fontFamily: "Inter, sans-serif"
    fontWeight: 400
rounded:
  sm: "4px"
  md: "8px"
  lg: "16px"
  full: "9999px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "32px"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.neutral-surface}"
    rounded: "{rounded.md}"
    padding: "12px 24px"
---

# Design System: CampusHub

## 1. Overview

**Creative North Star: "The Academic Anchor"**

CampusHub's visual language is clean, structured, and friendly, taking direct inspiration from the mobile app's light theme. It prioritizes clarity over density, ensuring that both students and faculty can navigate complex academic workflows without feeling overwhelmed. The system explicitly rejects the dense, cluttered aesthetics of legacy academic portals and generic corporate templates.

**Key Characteristics:**
- Teal and crisp white surfaces.
- Highly legible, structural typography.
- Tonal layering over heavy shadows.

## 2. Colors

The palette is rooted in a confident deep teal, paired with vibrant mint accents and very clean, cool-tinted neutral surfaces.

### Primary
- **Deep Teal** (#006D77): The core brand color, used for primary actions, heavy structural elements, and critical brand moments.
- **Teal Dark** (#004D54): Used for hover states and strong contrast text on light teal backgrounds.
- **Teal Light** (#83C5BE): Used for soft backgrounds and secondary brand expressions.

### Secondary
- **Mint Accent** (#14B8A6): A vibrant, energetic accent used to draw attention to interactive elements, active states, or progress indicators.

### Neutral
- **Background Light** (#F8FAFB): The main app background canvas.
- **Surface Light** (#FFFFFF): The background for elevated cards, modals, and distinct content blocks.
- **Text Primary** (#1C2B33): Deep slate used for main body copy and headings, offering softer contrast than pure black.
- **Text Secondary** (#6B7280): Used for metadata, labels, and less critical text.

## 3. Typography

**Display Font:** Inter
**Body Font:** Inter

**Character:** Clean, highly legible, and objective. Inter provides a reliable and accessible reading experience for dense data and academic content.

### Hierarchy
- **Display** (Bold, 32px+): Hero headlines and major page titles.
- **Headline** (SemiBold, 24px): Section headers and major card titles.
- **Title** (Medium, 18px): Sub-sections and standard card titles.
- **Body** (Regular, 16px): Standard reading text. Line length should be capped at 65–75ch.
- **Label** (Medium, 14px): Input labels, small buttons, and metadata.

## 4. Elevation

The system relies primarily on tonal distinction (Surface vs Background) rather than heavy drop shadows to create structure. Shadows are reserved for floating elements.

### Shadow Vocabulary
- **Modal Shadow** (`box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1), 0 8px 10px -6px rgba(0, 0, 0, 0.1)`): Used exclusively for modals, dropdowns, and floating popovers to ensure they sit clearly above the rest of the page.

**The Flat-By-Default Rule.** Surfaces sit flat on the background by default. Distinction is created through border colors or tonal background shifts (`neutral-surface` vs `neutral-bg`).

## 5. Components

### Buttons
- **Shape:** Softly rounded (8px radius).
- **Primary:** Deep Teal background with white text, providing strong, confident calls to action.
- **Hover / Focus:** Transitions to Teal Dark for a clear interactive response.

### Cards / Containers
- **Corner Style:** 16px radius for a friendly, modern feel.
- **Background:** Crisp white (`#FFFFFF`) sitting on the slightly off-white background (`#F8FAFB`).
- **Border:** Subtle 1px solid `divider` color (`#E5E7EB`) to define the edge cleanly without relying on shadow.

### Inputs / Fields
- **Style:** 8px radius, white background, defined by a 1px `divider` border.
- **Focus:** The border shifts to Primary Teal to clearly indicate the active field.

### Navigation
- Top navigation is a clean white surface with a bottom border, while side navigation utilizes the slight background tone to separate from the main content area.

## 6. Do's and Don'ts

### Do:
- **Do** rely on the Mobile Light Theme's exact color values (Teal and Mint) for all new Vue components.
- **Do** use `Text Primary` (#1C2B33) instead of pure black for better reading comfort.
- **Do** prioritize spacing and tonal shifts over lines and shadows to separate content.

### Don't:
- **Don't** build outdated, cluttered academic portals (avoid tiny text and dense, unreadable tables).
- **Don't** use generic corporate bootstrap templates or their default blue color schemes.
- **Don't** use heavy, dark drop-shadows on standard content cards.
