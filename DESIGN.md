---
version: "alpha"
name: "Potency Ledger"
description: "Editorial QC-laboratory learning interface for USP <1033> Biological Assay Validation. Warm paper, slate ink, two assay colors (Standard and Test), and a strict pass/fail pair."
colors:
  paper: "#FAF9F6"
  card: "#FFFFFF"
  band: "#F0EEE9"
  hairline: "#E0DDD5"
  ink: "#16222F"
  body: "#2E3A46"
  muted: "#5F6B78"
  standard: "#1B5E8A"
  test: "#A8620A"
  pass: "#2A7B6F"
  fail: "#C44536"
  caution: "#9A6B00"
  cover: "#16222F"
  on-cover: "#F4F1EA"
typography:
  display:
    fontFamily: "Georgia, 'Times New Roman', serif"
    fontSize: "2.75rem"
    fontWeight: 400
    lineHeight: 1.1
    letterSpacing: "-0.01em"
  h2:
    fontFamily: "Segoe UI, system-ui, sans-serif"
    fontSize: "1.5rem"
    fontWeight: 600
    lineHeight: 1.25
  h3:
    fontFamily: "Segoe UI, system-ui, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 600
    lineHeight: 1.35
  body-md:
    fontFamily: "Segoe UI, system-ui, sans-serif"
    fontSize: "0.9688rem"
    fontWeight: 400
    lineHeight: 1.6
  kicker:
    fontFamily: "Segoe UI, system-ui, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 700
    letterSpacing: "0.12em"
  mono-readout:
    fontFamily: "Consolas, 'Cascadia Mono', monospace"
    fontSize: "0.875rem"
    fontFeature: "tnum"
rounded:
  sm: "4px"
  md: "8px"
  lg: "12px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "48px"
components:
  page:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.body}"
  hero:
    backgroundColor: "{colors.cover}"
    textColor: "{colors.on-cover}"
    padding: "{spacing.xl}"
  panel:
    backgroundColor: "{colors.card}"
    textColor: "{colors.body}"
    rounded: "{rounded.lg}"
    padding: "{spacing.lg}"
  button-primary:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.card}"
    rounded: "{rounded.sm}"
    padding: "8px 14px"
  button-secondary:
    backgroundColor: "{colors.band}"
    textColor: "{colors.ink}"
    rounded: "{rounded.sm}"
    padding: "8px 14px"
  verdict-pass:
    backgroundColor: "{colors.pass}"
    textColor: "{colors.card}"
    rounded: "{rounded.sm}"
  verdict-fail:
    backgroundColor: "{colors.fail}"
    textColor: "{colors.card}"
    rounded: "{rounded.sm}"
  source-tag:
    backgroundColor: "{colors.band}"
    textColor: "{colors.muted}"
    typography: "{typography.mono-readout}"
---

## Overview

Potency Ledger is the design system for an interactive course on USP general chapter <1033> Biological Assay Validation. The reader is a QC analyst or validation scientist. The interface reads like an annotated scientific briefing: one idea per panel, every number traceable to a USP section or table, and every chart driven by live calculations rather than pictures.

## Colors

- **Paper (#FAF9F6)** is the page. **Card (#FFFFFF)** holds interactive panels, separated by **Hairline (#E0DDD5)** borders.
- **Ink (#16222F)** is for headings and primary buttons. **Body (#2E3A46)** is running text. **Muted (#5F6B78)** is captions and source tags.
- **Standard (#1B5E8A)** always means the Reference Standard curve or data. **Test (#A8620A)** always means the Test sample. The two never swap roles.
- **Pass (#2A7B6F)** and **Fail (#C44536)** are reserved for verdicts against an acceptance criterion and for acceptance bands. **Caution (#9A6B00)** marks a value that exceeds a criterion but is accepted with justification (the 1.00 level IP of 8.5% in the USP example).
- The hero uses **Cover (#16222F)** with **On-cover (#F4F1EA)** text.

## Typography

- Display headings use a serif (Georgia) to signal an editorial reading experience. Everything else is Segoe UI.
- Every numeric readout uses Consolas with tabular figures so values do not jitter while sliders move.
- Kickers are small uppercase labels that name the USP section a panel teaches (for example "Section 2.5").
- Headings are sentence case. No decorative emojis.

## Layout

- Desktop: a 260px sticky module rail on the left (module list, progress), a reading column up to 980px on the right.
- Each module opens with a kicker, a one-sentence takeaway title, and two to four short paragraphs, then one or more interactive panels.
- Mobile (under 900px): the rail collapses to a top bar.

## Elevation and depth

Flat. Panels use a 1px hairline border and no drop shadows. Depth comes from the paper/card tonal step and the dark hero.

## Shapes

4px corners on buttons and inputs, 12px on panels. Chart marks: circles for Standard, squares for Test, diamonds for point estimates (matching USP Figure 1).

## Motion

- Motion explains a concept and is never decoration. Allowed motion: curves drawing in, a Test curve sliding along log dose to show relative potency, histograms morphing under log transformation, confidence intervals growing and settling into an acceptance band, DOE runs lighting up in order, variance bars shrinking as runs are added.
- Easing: cubic-bezier(0.22, 1, 0.36, 1), 400 to 900 ms.
- A global "Pause motion" control stops all looping animation. `prefers-reduced-motion: reduce` disables looping animation by default.

## Components

- **Panel:** white card, title row with a source tag on the right (for example "USP Table 7").
- **Slider row:** label, range input, live mono readout.
- **Verdict chip:** pass or fail color with a plain-language reason ("90% CI inside -10.7% to 12%").
- **Formula block:** monospace formula and the same formula with the current numbers substituted.
- **Quiz card:** question, options, feedback with the USP section that answers it.

## Do's and don'ts

- Do cite the USP section or table on every panel that shows a number from the chapter.
- Do compute values live from USP Table 4 instead of hard-coding results.
- Do label illustrative or simulated data as illustrative.
- Don't use em dashes, decorative emojis, fake telemetry, or controls that are not wired to state.
- Don't use Pass/Fail colors for anything except verdicts.
