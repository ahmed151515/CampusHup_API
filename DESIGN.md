---
name: CampusHub Web App Design System
description: Vibrant, collaborative, and highly structured web workspace with active, tactile controls.
colors:
  primary: "#006D77"
  primary-dark: "#004D54"
  primary-light: "#83C5BE"
  accent: "#14B8A6"
  accent-light: "#9ADDE3"
  neutral-bg: "#F8FAFB"
  neutral-surface: "#FFFFFF"
  neutral-surface-variant: "#F0F4F8"
  neutral-bg-dark: "#0F1A1C"
  neutral-surface-dark: "#1A2C2F"
  neutral-surface-variant-dark: "#223538"
  text-primary: "#1C2B33"
  text-primary-dark: "#E8F0F2"
  text-secondary: "#6B7280"
  text-secondary-dark: "#9CA3AF"
  success: "#2E7D32"
  error: "#E57373"
typography:
  display:
    fontFamily: "Inter, system-ui, -apple-system, sans-serif"
    fontWeight: 700
    fontSize: "clamp(2rem, 5vw, 2.75rem)"
    lineHeight: "1.2"
  headline:
    fontFamily: "Inter, system-ui, -apple-system, sans-serif"
    fontWeight: 700
    fontSize: "1.5rem"
    lineHeight: "1.3"
  title:
    fontFamily: "Inter, system-ui, -apple-system, sans-serif"
    fontWeight: 600
    fontSize: "1.125rem"
    lineHeight: "1.4"
  body:
    fontFamily: "Inter, system-ui, -apple-system, sans-serif"
    fontWeight: 400
    fontSize: "0.875rem"
    lineHeight: "1.5"
  label:
    fontFamily: "Inter, system-ui, -apple-system, sans-serif"
    fontWeight: 500
    fontSize: "0.75rem"
    lineHeight: "1.4"
rounded:
  sm: "4px"
  md: "10px"
  lg: "12px"
  xl: "20px"
  pill: "9999px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "20px"
  xxl: "24px"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.neutral-surface}"
    rounded: "{rounded.md}"
    padding: "12px 24px"
  button-secondary:
    backgroundColor: "{colors.neutral-surface}"
    textColor: "{colors.primary}"
    rounded: "{rounded.md}"
    padding: "12px 24px"
  card-container:
    backgroundColor: "{colors.neutral-surface}"
    rounded: "{rounded.xl}"
    padding: "16px"
  chip-action:
    backgroundColor: "rgba(20, 184, 166, 0.1)"
    textColor: "{colors.accent}"
    rounded: "{rounded.lg}"
    padding: "9px 6px"
---

# Design System: CampusHub Web App

## 1. Overview

**Creative North Star: "The Academic Aviary"**

CampusHub represents a vibrant, collaborative, and highly structured web workspace for students, professors, and administrators. Guided by "The Academic Aviary," the interface serves as a lively, interconnected hub. It mimics an active campus ecosystem: information flows naturally, tasks are clearly organized, and every interaction feels tactile, responsive, and immediate. 

The aesthetic avoids the dry, listless tables of legacy university portals, while rejecting the over-decorated, low-density patterns of typical SaaS marketing landing pages. Visual components are structured to maximize data density and clean readability. State-driven animations and custom CSS ambient shadows breathe life into the UI, making daily campus tracking feel modern and rewarding on desktop and mobile browsers.

### RTL / Bidirectional Support
CampusHub must support Arabic (RTL) as a runtime-toggleable direction alongside the default LTR layout. RTL is not a separate design — it is a mirrored application of the same tokens. No new colors, radii, or type scale are introduced for RTL.
Direction is controlled by setting `dir="rtl"` / `dir="ltr"` on the root `<html>` element, driven by a UI-prefs store (not per-component conditionals). Do not hardcode direction-specific classes in components. If a component only works in one direction, that's a bug — fix with logical properties instead.

**Key Characteristics:**
- **Tactile feedback**: Micro-interactions respond with subtle scale shifts and state-driven highlights on hover, focus, and click.
- **Interconnected visual flow**: Soft gradients and CSS shadows bind related elements.
- **Dynamic light & dark scaling**: A dual-theme design that scales cleanly from daytime classroom usage to late-night study sessions.
- **Logical Property Foundation**: All directional spacing and positioning are implemented using logical CSS properties, making RTL mirroring automatic.

## 2. Colors

The color palette centers on professional, deep academic teals layered with bright, energetic collaborative accents.

### Primary
- **Campus Pine** (#006D77 / oklch(47.4% 0.116 200.7)): Used for core actions, branding elements, primary buttons, and major header banners.
- **Deep Forest Teal** (#004D54 / oklch(34.8% 0.082 199.1)): The anchor for primary dark mode containers and header states.
- **Mint Mist** (#83C5BE / oklch(75.5% 0.093 194.2)): Used for light highlights and primary accent borders.

### Secondary
- **Vibrant Turquoise** (#14B8A6 / oklch(67.9% 0.172 178.6)): Represents the energetic collaboration of student life. Used for secondary highlights, focus lines, active states, and chat indicators.
- **Bright Cyan** (#9ADDE3 / oklch(83.9% 0.097 197.8)): Active background tint and focus outlines.

### Neutral
- **Soft Slate White** (#F8FAFB / oklch(98.1% 0.007 236.7)): Canonical light-mode app background.
- **Pure White** (#FFFFFF / oklch(100% 0)): Surface color for cards, list items, and inputs in light mode.
- **Midnight Slate** (#0F1A1C / oklch(14.7% 0.021 202.9)): Deep, comfortable dark-mode app background.
- **Dark Surface** (#1A2C2F / oklch(21.4% 0.029 203.2)): Surface color for cards, list items, and inputs in dark mode.
- **Deep Slate Gray** (#1C2B33 / oklch(21.8% 0.038 238.1)): Deep ink tone for body text in light mode.
- **Ice Slate** (#E8F0F2 / oklch(93.8% 0.015 204.6)): Clean ink tone for body text in dark mode.

### Named Rules
**The Rarity of Accent Rule.** The Vibrant Turquoise accent is reserved strictly for interactive feedback, indicators, and focus states. It must not exceed 10% of any screen surface to preserve its significance.
**The Dual Contrast Rule.** Text elements must never use un-tinted mid-grays on background colors. Gray text must be shifted slightly toward Slate or Teal to prevent a washed-out appearance.

## 3. Typography

**Display Font:** Inter, system-ui, -apple-system, sans-serif
**Body Font:** Inter, system-ui, -apple-system, sans-serif
**Label/Mono Font:** Inter, system-ui, -apple-system, sans-serif

The font hierarchy is built entirely on the Inter family, leveraging varying weights (Regular, Medium, SemiBold, Bold) to communicate structural importance.

### RTL / Arabic Fallback
Inter does not have native Arabic glyph support. Define a fallback stack for RTL text: `font-family: Inter, "Noto Sans Arabic", system-ui, sans-serif` applied only when `dir="rtl"` / `lang="ar"`, so Latin content in an RTL context still renders in Inter.
Arabic scripts often need slightly taller line-height for the same point size to avoid diacritic/ascender clipping. Re-verify the type scale's line-height values with the Arabic fallback font at each breakpoint as a check, rather than a preemptive change. Keep Western Arabic numerals (0–9) in RTL mode by default.

### Hierarchy
- **Display** (Bold, `clamp(2rem, 5vw, 2.75rem)` / ~32px to 44px, line-height 1.2): Reserved for major hero stats, numbers, and primary onboarding headlines.
- **Headline** (Bold, `1.5rem` / ~24px, line-height 1.3): Section titles like "My Subjects" or "Announcements".
- **Title** (SemiBold, `1.125rem` / ~18px, line-height 1.4): Card headings, subject names, or item list headers.
- **Body** (Regular, `0.875rem` / ~14px, line-height 1.5): Description text, instructions, and messages. Limited to a maximum line length of 70ch.
- **Label** (SemiBold/Medium, `0.75rem` / ~12px, line-height 1.4): Action chip labels, meta tags, and subtitle lines.

### Named Rules
**The Double-San Rule.** Never pair different geometric sans-serifs. Typography shifts must rely purely on scale, weight, and letter-spacing within the Inter family.
**The Balanced Headline Rule.** Heading texts (Headline and Display) must use balanced wrapping structures (`text-wrap: balance`) to prevent orphans on narrow screen devices.

## 4. Elevation

CampusHub uses dynamic, colored ambient shadows and clean CSS tonal layers to suggest depth instead of traditional gray blurs.

### Shadow Symmetry in RTL
The colored ambient shadows are directionally neutral (soft, centered blur) — no change is needed for RTL. Do not add asymmetric offset to shadows; keep them symmetric so they never require mirroring.

### Shadow Vocabulary
- **Ambient Accent Low** (`box-shadow: 0 6px 16px rgba(0, 109, 119, 0.15)`): Soft colored ambient shadow reflecting the container's accent color. Used under subject cards to bind them to their color role.
- **Ambient Brand Glow** (`box-shadow: 0 8px 24px rgba(20, 184, 166, 0.25)`): Vibrant shadow utilizing the primary brand colors (Primary to Accent gradient). Used under main dashboard stats and primary info indicators.

### Named Rules
**The Tonal Layering Rule.** Rather than piling shadows on top of shadows, nested card structures are prohibited. Information depth is conveyed by shifting backgrounds from Surface (#FFFFFF / #1A2C2F) to Surface Variant (#F0F4F8 / #223538).
**The State-Driven Elevation Rule.** Elevation must increase dynamically when a card is actively pressed or hovered, giving the user immediate physical validation.

## 5. Components

### RTL Logical Positioning
Use logical CSS/Tailwind properties everywhere, never physical ones:
- `margin-inline-start` / `margin-inline-end` (Tailwind `ms-*`, `me-*`) — not `margin-left` / `margin-right`.
- `padding-inline-start` / `padding-inline-end` (Tailwind `ps-*`, `pe-*`) — not `padding-left` / `padding-right`.
- `inset-inline-start` / `inset-inline-end` (Tailwind `start-*`, `end-*`) — not `left` / `right`.
- `text-align: start` / `text-align: end` (Tailwind `text-start`, `text-end`) — not `text-align: left` / `right`.
- `border-inline-start` — not `border-left`.

### Buttons
- **Shape:** Soft rectangular with medium curvature (`10px` / `12px` / `0.625rem` radius).
- **Primary (`.btn-primary`):** Drenched in Campus Pine (#006D77) with white text, using `12px` vertical and `24px` horizontal padding.
- **States:** Scaling down to `0.985` scale on active press (`transform: scale(0.985)`). Hover transition shifts background color to Deep Forest Teal (#004D54). Disabled state shifts to Surface Variant with secondary gray ink.

### Chips (Action Chips)
- **Shape:** Firm rounded corners (`12px` / `0.75rem` radius).
- **Style:** Background tinted with the parent card's accent color at 10% opacity, framed with a 1px border at 25% opacity. Uses logical inline spacing for internal icons and labels to prevent RTL layout bugs.
- **Press State:** Micro-animates with a scale transition down to `0.96` on click/active state.

### Cards / Containers (`.card-container`)
- **Corner Style:** Broad, modern curves (`20px` / `1.25rem` radius).
- **Background:** Surface (#FFFFFF) in light mode; Dark Surface (#1A2C2F) in dark mode.
- **Border:** Borderless, utilizing ambient color-matched shadows (`box-shadow` configurations) to separate containers from the background.

### Inputs / Fields (`.form-input`)
- **Style:** Stroke boundary (1px) with standard `10px` corner shape.
- **Focus:** Border transitions to a double-width stroke of Campus Pine (#006D77) or Vibrant Turquoise (#14B8A6) with a subtle focus glow (`box-shadow`). Symmetric focus border thickness needs no RTL changes.

### Navigation
- **Style:** Flat side nav or top nav using clean, flat slate tint. Icons show active states using the Accent color. Item order stays in reading order: the first tab is logically "first", automatically reversing visually in RTL.
- **Sidebar (Desktop):** Mirrors to the right-hand side in RTL using `inset-inline-start: 0` (Tailwind `start-0`), not `left-0`.

### Icon Mirroring
- **Do mirror** directional icons (back/forward arrows, chevrons, "send" arrows, expand/collapse carets) using a `transform: scaleX(-1)` under RTL mode.
- **Do NOT mirror** fixed real-world meaning icons (clocks, checkmarks, QR codes, avatars, media play/pause, logos).

## 6. Do's and Don'ts

### Do:
- **Do** use logical properties (`start`/`end`) instead of physical ones (`left`/`right`) for all margins, padding, and positioning.
- **Do** use custom ambient/spot colored shadows under major dashboard cards to create a warm, theme-matched glow.
- **Do** apply micro-scale animations (e.g., scale down to `0.96` on active click) to all interactive items.
- **Do** verify contrast scores: text elements must strictly hit WCAG contrast values against their background colors.
- **Do** toggle `dir="rtl"` on the root `<html>` element to mirror LTR layouts automatically.

### Don't:
- **Don't** use standard gray borders or deep black dropshadows; these look outdated and clinical.
- **Don't** nest cards within other cards. Use clean tonal changes (Surface vs Surface Variant) to frame inner content.
- **Don't** allow long headers to overflow container widths on smaller viewports. Use balanced text wrapping or slightly reduced font scaling.
- **Don't** mirror non-directional icons (like clocks, checkmarks, play buttons, or the app logo).
- **Don't** hardcode direction-specific classes (e.g. `ml-4`) in components.

### Named Rules
**The Logical-Only Rule.** No component may reference `left`, `right`, `ml-`, `mr-`, `pl-`, or `pr-` directly. All directional spacing and positioning must use logical (`start`/`end`) equivalents.
