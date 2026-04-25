# Frontend Plan — Spotter UI
# Premium Route Fuel Optimizer Dashboard

**Version:** 2.0
**Date:** 2026-04-25

---

## 1. Overview

A single-page Django template UI that lets users enter start/end locations, see the optimized route on an interactive map, and review a detailed fuel plan — all in one clean, premium view.

**Tech:** Django templates + Leaflet.js (free open-source map) + Vanilla CSS (no framework bloat)

**Design Philosophy:** Dark, professional dashboard aesthetic. Think Bloomberg terminal meets Google Maps. No clutter, no unnecessary elements. Every pixel serves a purpose.

---

## 2. Design System

### 2.1 Color Palette

```
 ┌──────────────────────────────────────────────────────────────────────┐
 │  DARK SURFACES                                                      │
 │                                                                     │
 │  ██████  #0F1117   Page Background (deepest)                        │
 │  ██████  #151821   Section Background                               │
 │  ██████  #1A1D27   Card Background                                  │
 │  ██████  #1E2231   Card Background Hover                            │
 │  ██████  #2A2D3A   Borders, Dividers                                │
 │  ██████  #353849   Active/Selected Border                           │
 │                                                                     │
 │  ACCENT COLORS                                                      │
 │                                                                     │
 │  ██████  #4ADE80   Primary Green (savings, cheap, success, CTA)     │
 │  ██████  #22C55E   Green Hover (button hover)                       │
 │  ██████  #166534   Green Dark (green backgrounds)                   │
 │  ██████  #3B82F6   Blue (route line, links, focus rings)            │
 │  ██████  #1D4ED8   Blue Dark (blue backgrounds)                     │
 │  ██████  #F59E0B   Amber (medium price, warnings)                   │
 │  ██████  #EF4444   Red (expensive, errors, danger zone)             │
 │  ██████  #7C3AED   Purple (efficiency score accent)                 │
 │                                                                     │
 │  TEXT                                                               │
 │                                                                     │
 │  ██████  #F1F5F9   Primary Text (headings, important data)          │
 │  ██████  #CBD5E1   Secondary Text (body text)                       │
 │  ██████  #94A3B8   Muted Text (labels, captions)                    │
 │  ██████  #64748B   Dim Text (placeholders, disabled)                │
 │                                                                     │
 │  GRADIENTS                                                          │
 │                                                                     │
 │  ░░░░░░  #4ADE80 → #22C55E   Green CTA button gradient             │
 │  ░░░░░░  #3B82F6 → #1D4ED8   Blue accent gradient                  │
 │  ░░░░░░  #1A1D27 → #0F1117   Card fade-out gradient                │
 └──────────────────────────────────────────────────────────────────────┘
```

### 2.2 Typography

```
 ┌──────────────────────────────────────────────────────────────────────┐
 │  FONT FAMILIES                                                      │
 │                                                                     │
 │  Primary:    'Inter', system-ui, -apple-system, sans-serif          │
 │  Monospace:  'JetBrains Mono', 'Fira Code', monospace               │
 │                                                                     │
 │  SCALE                                                              │
 │                                                                     │
 │  App Title      24px / 700 weight / Inter        SPOTTER            │
 │  Section Head   18px / 600 weight / Inter        TRIP SUMMARY       │
 │  Card Title     15px / 600 weight / Inter        TOTAL FUEL COST    │
 │  Body           14px / 400 weight / Inter        Distance 2,790 mi  │
 │  Caption        12px / 400 weight / Inter        vs stopping random │
 │  Big Number     36px / 700 weight / JetBrains    $858.50            │
 │  Price          16px / 600 weight / JetBrains    $2.89/gal          │
 │  Table Data     13px / 400 weight / JetBrains    45.0               │
 │  Label/Tag      11px / 500 weight / Inter        CHEAPEST           │
 │                                                                     │
 │  LETTER SPACING                                                     │
 │                                                                     │
 │  Section heads: 0.08em (wide tracking for labels)                   │
 │  Big numbers:   -0.02em (tight for large numerals)                  │
 │  Body text:     0 (default)                                         │
 └──────────────────────────────────────────────────────────────────────┘
```

### 2.3 Spacing & Sizing

```
 ┌──────────────────────────────────────────────────────────────────────┐
 │  SPACING SCALE (used for padding, margins, gaps)                    │
 │                                                                     │
 │  4px   — tight (icon-to-text gap, inline spacing)                   │
 │  8px   — small (within components)                                  │
 │  12px  — compact (table cell padding)                               │
 │  16px  — default (card padding, section gaps)                       │
 │  24px  — medium (between cards, between sections)                   │
 │  32px  — large (major section spacing)                              │
 │  48px  — extra (page edge padding)                                  │
 │                                                                     │
 │  BORDER RADIUS                                                      │
 │                                                                     │
 │  4px   — buttons, tags, small elements                              │
 │  8px   — cards, input fields                                        │
 │  12px  — large cards, map container                                 │
 │  50%   — circular elements (markers, dots)                          │
 │                                                                     │
 │  SHADOWS (subtle glows on dark theme)                               │
 │                                                                     │
 │  Card:     0 1px 3px rgba(0,0,0,0.3), 0 1px 2px rgba(0,0,0,0.2)   │
 │  Elevated: 0 4px 12px rgba(0,0,0,0.4)                              │
 │  Glow:     0 0 20px rgba(74,222,128,0.15)  (green glow for CTA)    │
 │  Focus:    0 0 0 3px rgba(59,130,246,0.4)  (blue ring on focus)    │
 └──────────────────────────────────────────────────────────────────────┘
```

---

## 3. Full Page Wireframes — All States

### 3.1 STATE: Landing Page (First Visit — No Search Yet)

```
┌─────────────────────────────────────────────────────────────────────────────────────┐
│                                                                                     │
│  ┌─────────────────────────────────────────────────────────────────────────────────┐ │
│  │                                                                                 │ │
│  │   ⛽  S P O T T E R                                    Fuel Route Optimizer     │ │
│  │                                                                                 │ │
│  └─────────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                     │
│  ┌─────────────────────────────────────────────────────────────────────────────────┐ │
│  │                                                                                 │ │
│  │         FROM                                        TO                          │ │
│  │   ┌──────────────────────────────┐    ───▶    ┌──────────────────────────────┐  │ │
│  │   │  📍  Enter start location    │             │  📍  Enter end location      │  │ │
│  │   └──────────────────────────────┘             └──────────────────────────────┘  │ │
│  │                                                                                 │ │
│  │                         ┌─────────────────────────────┐                         │ │
│  │                         │                             │                         │ │
│  │                         │   ⚡ FIND OPTIMAL ROUTE     │                         │ │
│  │                         │                             │                         │ │
│  │                         └─────────────────────────────┘                         │ │
│  │                          green gradient bg, white text                          │ │
│  │                          subtle green glow shadow                               │ │
│  └─────────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                     │
│  ┌─────────────────────────────────────────────────────────────────────────────────┐ │
│  │                                                                                 │ │
│  │                                                                                 │ │
│  │                                                                                 │ │
│  │                                 ⛽                                              │ │
│  │                           (large fuel icon)                                     │ │
│  │                          64px, muted gray                                       │ │
│  │                                                                                 │ │
│  │                  Plan your most cost-effective                                  │ │
│  │                  fuel stops across America                                      │ │
│  │                  ─────────────────────────────                                  │ │
│  │                  (20px Inter, secondary text color)                             │ │
│  │                                                                                 │ │
│  │                  Enter a start and end location to get                          │ │
│  │                  your optimized fuel route with real prices.                    │ │
│  │                  (14px Inter, muted text color)                                 │ │
│  │                                                                                 │ │
│  │          ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐           │ │
│  │          │                 │ │                 │ │                 │           │ │
│  │          │   500 mi        │ │   10 mpg        │ │   6,700+        │           │ │
│  │          │   max range     │ │   efficiency    │ │   truck stops   │           │ │
│  │          │                 │ │                 │ │                 │           │ │
│  │          │  (green number) │ │  (blue number)  │ │  (purple num)   │           │ │
│  │          │  (gray label)   │ │  (gray label)   │ │  (gray label)   │           │ │
│  │          └─────────────────┘ └─────────────────┘ └─────────────────┘           │ │
│  │           card bg #1A1D27     card bg #1A1D27     card bg #1A1D27              │ │
│  │           border #2A2D3A      border #2A2D3A      border #2A2D3A               │ │
│  │                                                                                 │ │
│  │                                                                                 │ │
│  └─────────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                     │
│  ──────────────────────────────────────────────────────────────────────────────────── │
│   Spotter v1.0  │  OPIS Fuel Prices  │  OpenRouteService  │  OpenStreetMap          │
│   (12px, dim text #64748B, centered)                                                │
└─────────────────────────────────────────────────────────────────────────────────────┘
```

**Design notes for this state:**
- Page background: `#0F1117`
- Header: `#151821` bg, 56px height, bottom border `#2A2D3A`
- Logo "SPOTTER": Inter 24px bold, `#F1F5F9`, letter-spacing 0.15em
- Fuel icon before logo: `#4ADE80`
- Search card: `#1A1D27` bg, border `#2A2D3A`, border-radius 12px, padding 32px
- Input fields: `#0F1117` bg, border `#2A2D3A`, border-radius 8px, height 48px
- Input placeholder: `#64748B`, 14px Inter
- Input focus: border changes to `#3B82F6`, blue glow ring
- Arrow between inputs: `#94A3B8`, font-size 18px
- CTA button: gradient `#4ADE80` → `#22C55E`, white text 15px 600 weight
- CTA button: height 48px, width 280px, border-radius 8px
- CTA hover: brightness +10%, shadow `0 0 20px rgba(74,222,128,0.3)`
- Hero section: centered, max-width 600px
- Stat cards: 3-column grid, gap 16px, padding 24px

---

### 3.2 STATE: Input Focused (User Typing)

```
┌─────────────────────────────────────────────────────────────────────────────────────┐
│                                                                                     │
│  ┌─ HEADER ────────────────────────────────────────────────────────────────────────┐ │
│  │   ⛽  S P O T T E R                                    Fuel Route Optimizer     │ │
│  └─────────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                     │
│  ┌─ SEARCH CARD ──────────────────────────────────────────────────────────────────┐ │
│  │                                                                                 │ │
│  │         FROM                                        TO                          │ │
│  │   ┌──────────────────────────────┐            ┌──────────────────────────────┐  │ │
│  │   │  📍  New York, N|            │  ───▶      │  📍  Enter end location      │  │ │
│  │   └──────────────────────────────┘            └──────────────────────────────┘  │ │
│  │    ↑ BLUE BORDER + GLOW                        ↑ default gray border           │ │
│  │    ↑ bg lightens to #1E2231                                                    │ │
│  │                                                                                 │ │
│  │                         ┌─────────────────────────────┐                         │ │
│  │                         │   ⚡ FIND OPTIMAL ROUTE     │                         │ │
│  │                         └─────────────────────────────┘                         │ │
│  │                                                                                 │ │
│  └─────────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                     │
│                         (hero section still visible below)                          │
│                                                                                     │
└─────────────────────────────────────────────────────────────────────────────────────┘
```

**Focus state details:**
- Active input: border `#3B82F6`, shadow `0 0 0 3px rgba(59,130,246,0.4)`
- Active input bg: `#1E2231` (slightly lighter than default)
- Text color in input: `#F1F5F9`
- Cursor: white blinking
- Location pin icon: changes from `#64748B` to `#3B82F6` when focused

---

### 3.3 STATE: Loading (After User Clicks "Find Optimal Route")

```
┌─────────────────────────────────────────────────────────────────────────────────────┐
│                                                                                     │
│  ┌─ HEADER ────────────────────────────────────────────────────────────────────────┐ │
│  │   ⛽  S P O T T E R                                    Fuel Route Optimizer     │ │
│  └─────────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                     │
│  ┌─ SEARCH CARD ──────────────────────────────────────────────────────────────────┐ │
│  │                                                                                 │ │
│  │         FROM                                        TO                          │ │
│  │   ┌──────────────────────────────┐            ┌──────────────────────────────┐  │ │
│  │   │  📍  New York, NY            │  ───▶      │  📍  Los Angeles, CA         │  │ │
│  │   └──────────────────────────────┘            └──────────────────────────────┘  │ │
│  │    (both inputs disabled during loading — opacity 0.6)                          │ │
│  │                                                                                 │ │
│  │                         ┌─────────────────────────────┐                         │ │
│  │                         │   ◠  CALCULATING...         │                         │ │
│  │                         └─────────────────────────────┘                         │ │
│  │                          button disabled, spinner animates                      │ │
│  │                          bg changes to #166534 (darker green)                   │ │
│  │                                                                                 │ │
│  └─────────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                     │
│  ┌─────────────────────────────────────────────────────────────────────────────────┐ │
│  │                                                                                 │ │
│  │                                                                                 │ │
│  │                                                                                 │ │
│  │                ┌──────────────────────────────────────────┐                      │ │
│  │                │                                          │                      │ │
│  │                │   ✅  Route found — 2,790 miles          │                      │ │
│  │                │       (green checkmark, white text)      │                      │ │
│  │                │                                          │                      │ │
│  │                │   ◠   Scanning 847 fuel stations...      │                      │ │
│  │                │       (spinning icon, muted text)        │                      │ │
│  │                │                                          │                      │ │
│  │                │   ○   Optimizing fuel stops              │                      │ │
│  │                │       (gray circle, dim text = pending)  │                      │ │
│  │                │                                          │                      │ │
│  │                │   ○   Building your fuel plan            │                      │ │
│  │                │       (gray circle, dim text = pending)  │                      │ │
│  │                │                                          │                      │ │
│  │                └──────────────────────────────────────────┘                      │ │
│  │                 card bg #1A1D27, border #2A2D3A                                 │ │
│  │                 steps appear one by one with 500ms delay                        │ │
│  │                 spinner is CSS animation (rotate 360deg)                        │ │
│  │                                                                                 │ │
│  │                                                                                 │ │
│  └─────────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                     │
└─────────────────────────────────────────────────────────────────────────────────────┘
```

**Loading state progression (simulated for UX feel):**
```
Time 0.0s:  ◠ Calculating optimal route...
Time 0.3s:  ✅ Route found — 2,790 miles
            ◠ Scanning 847 fuel stations...
Time 0.6s:  ✅ Route found — 2,790 miles
            ✅ 847 fuel stations scanned
            ◠ Optimizing fuel stops...
Time 0.9s:  (API response arrives, render results)
```

---

### 3.4 STATE: Error (Route Not Found / API Failure)

```
┌─────────────────────────────────────────────────────────────────────────────────────┐
│                                                                                     │
│  ┌─ HEADER ────────────────────────────────────────────────────────────────────────┐ │
│  │   ⛽  S P O T T E R                                    Fuel Route Optimizer     │ │
│  └─────────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                     │
│  ┌─ SEARCH CARD ──────────────────────────────────────────────────────────────────┐ │
│  │                                                                                 │ │
│  │         FROM                                        TO                          │ │
│  │   ┌──────────────────────────────┐            ┌──────────────────────────────┐  │ │
│  │   │  📍  asdfasdf                │  ───▶      │  📍  Los Angeles, CA         │  │ │
│  │   └──────────────────────────────┘            └──────────────────────────────┘  │ │
│  │    ↑ RED BORDER (invalid input)                                                │ │
│  │                                                                                 │ │
│  │                         ┌─────────────────────────────┐                         │ │
│  │                         │   ⚡ FIND OPTIMAL ROUTE     │                         │ │
│  │                         └─────────────────────────────┘                         │ │
│  │                                                                                 │ │
│  └─────────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                     │
│  ┌─ ERROR BANNER ─────────────────────────────────────────────────────────────────┐ │
│  │                                                                                 │ │
│  │   ⚠️  Could not find a route between these locations                            │ │
│  │                                                                                 │ │
│  │   Please check your input and try again. Use format: "City, State"              │ │
│  │                                                                                 │ │
│  │   Examples:   New York, NY   •   Chicago, IL   •   Houston, TX                  │ │
│  │               Miami, FL      •   Seattle, WA   •   Denver, CO                   │ │
│  │                                                                                 │ │
│  │   bg: #1A1D27, left-border: 4px solid #EF4444                                  │ │
│  │   icon ⚠️ is #F59E0B, title is #F1F5F9, body is #94A3B8                         │ │
│  │   examples are #CBD5E1 with • separator in #64748B                              │ │
│  │                                                          [ ✕ DISMISS ]          │ │
│  │                                                                                 │ │
│  └─────────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                     │
└─────────────────────────────────────────────────────────────────────────────────────┘
```

**Additional error states:**

```
API Timeout Error:
┌──────────────────────────────────────────────────────────────────┐
│  ⚠️  Routing service is temporarily unavailable                  │
│                                                                  │
│  The map API is not responding. Please try again in a moment.    │
│                                                          [ ✕ ]   │
└──────────────────────────────────────────────────────────────────┘

No Fuel Stations Error:
┌──────────────────────────────────────────────────────────────────┐
│  ⚠️  No fuel stations found along this route                     │
│                                                                  │
│  We couldn't find any truck stops near your route. Try a         │
│  longer route or different locations.                            │
│                                                          [ ✕ ]   │
└──────────────────────────────────────────────────────────────────┘

Empty Input Error:
┌──────────────────────────────────────────────────────────────────┐
│  ⚠️  Please enter both start and end locations                   │
│                                                          [ ✕ ]   │
└──────────────────────────────────────────────────────────────────┘
```

---

### 3.5 STATE: Results — Full Page (Primary View)

This is the main wireframe. Every element is annotated with exact styles.

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│ bg: #0F1117                                                                                     │
│                                                                                                 │
│ ┌─ HEADER ─────────────────────────────────────────────────────────────────────────────────────┐ │
│ │ bg: #151821 | h: 56px | border-bottom: 1px solid #2A2D3A                                    │ │
│ │                                                                                              │ │
│ │   ⛽  S P O T T E R                                           Fuel Route Optimizer           │ │
│ │   #4ADE80  #F1F5F9 24px bold 0.15em spacing                  #94A3B8 14px                    │ │
│ │                                                                                              │ │
│ └──────────────────────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                                 │
│ ┌─ SEARCH CARD ────────────────────────────────────────────────────────────────────────────────┐ │
│ │ bg: #1A1D27 | border: 1px solid #2A2D3A | radius: 12px | padding: 24px | margin-bot: 24px  │ │
│ │                                                                                              │ │
│ │      FROM                                                    TO                              │ │
│ │      #94A3B8 11px 500wt 0.08em                               #94A3B8 11px 500wt              │ │
│ │                                                                                              │ │
│ │ ┌────────────────────────────────┐          ┌────────────────────────────────┐                │ │
│ │ │ 📍 New York, NY               │  ───▶    │ 📍 Los Angeles, CA            │                │ │
│ │ └────────────────────────────────┘          └────────────────────────────────┘                │ │
│ │  bg: #0F1117 | border: #2A2D3A             arrow: #94A3B8                                   │ │
│ │  h: 48px | radius: 8px | 14px Inter                                                        │ │
│ │                                                                                              │ │
│ │                      ┌─────────────────────────────┐                                         │ │
│ │                      │   ⚡ FIND OPTIMAL ROUTE     │                                         │ │
│ │                      └─────────────────────────────┘                                         │ │
│ │                       gradient #4ADE80→#22C55E | 15px 600 white                              │ │
│ │                                                                                              │ │
│ └──────────────────────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                                 │
│ ┌─ MAP + SUMMARY ROW ────────────────────────── gap: 24px ────────────────────────────────────┐ │
│ │                                                                                              │ │
│ │ ┌─ MAP PANEL ─── 60% width ──────────────────────┐  ┌─ SUMMARY ─── 40% width ────────────┐ │ │
│ │ │ bg: #1A1D27 | border: 1px solid #2A2D3A        │  │ bg: #1A1D27 | border: #2A2D3A      │ │ │
│ │ │ radius: 12px | overflow: hidden                 │  │ radius: 12px | padding: 24px       │ │ │
│ │ │ min-height: 500px                               │  │                                    │ │ │
│ │ │                                                 │  │  TRIP SUMMARY                      │ │ │
│ │ │  ┌─────────────────────────────────────────┐    │  │  #94A3B8 11px 500wt 0.08em          │ │ │
│ │ │  │                                         │    │  │  border-bottom: 1px #2A2D3A        │ │ │
│ │ │  │     Dark map tiles (CartoDB Dark Matter) │    │  │                                    │ │ │
│ │ │  │                                         │    │  │  ┌────────────────────────────────┐│ │ │
│ │ │  │     ● A                                 │    │  │  │  📏  Distance    2,790.5 mi   ││ │ │
│ │ │  │     ║                                   │    │  │  │      #94A3B8     #F1F5F9 mono ││ │ │
│ │ │  │     ║  thick blue line (#3B82F6, 4px)   │    │  │  │                                ││ │ │
│ │ │  │     ║                                   │    │  │  │  ⏱️   Duration    40h 12m       ││ │ │
│ │ │  │     ⛽ 1                                │    │  │  │      #94A3B8     #F1F5F9 mono ││ │ │
│ │ │  │     ║  (green marker — cheap)           │    │  │  │                                ││ │ │
│ │ │  │     ║                                   │    │  │  │  ⛽  Fuel Stops  5             ││ │ │
│ │ │  │     ⛽ 2                                │    │  │  │      #94A3B8     #F1F5F9 mono ││ │ │
│ │ │  │     ║  (green marker)                   │    │  │  └────────────────────────────────┘│ │ │
│ │ │  │     ║                                   │    │  │   bg: #151821, radius: 8px         │ │ │
│ │ │  │     ⛽ 3                                │    │  │   padding: 16px, margin-bot: 16px  │ │ │
│ │ │  │     ║  (yellow marker — mid price)      │    │  │                                    │ │ │
│ │ │  │     ║                                   │    │  │  ┌────────────────────────────────┐│ │ │
│ │ │  │     ⛽ 4                                │    │  │  │                                ││ │ │
│ │ │  │     ║  (green marker)                   │    │  │  │   TOTAL FUEL COST              ││ │ │
│ │ │  │     ║                                   │    │  │  │   #94A3B8 11px 500wt            ││ │ │
│ │ │  │     ⛽ 5                                │    │  │  │                                ││ │ │
│ │ │  │     ║  (amber marker — expensive but    │    │  │  │   $ 858.50                     ││ │ │
│ │ │  │     ║   necessary)                      │    │  │  │   #4ADE80 36px 700 JetBrains  ││ │ │
│ │ │  │     ║                                   │    │  │  │                                ││ │ │
│ │ │  │     ● B                                 │    │  │  │   280.0 gal @ avg $3.07/gal    ││ │ │
│ │ │  │                                         │    │  │  │   #94A3B8 13px JetBrains       ││ │ │
│ │ │  │                                         │    │  │  │                                ││ │ │
│ │ │  └─────────────────────────────────────────┘    │  │  └────────────────────────────────┘│ │ │
│ │ │                                                 │  │   bg: #151821, border: 1px #166534 │ │ │
│ │ │  [+]  zoom in     (top-right of map)            │  │   (green-tinted border for emphasis)│ │ │
│ │ │  [-]  zoom out                                  │  │   radius: 8px, padding: 24px       │ │ │
│ │ │                                                 │  │                                    │ │ │
│ │ │  Markers:                                       │  │  ┌────────────────────────────────┐│ │ │
│ │ │  ● A = #4ADE80 circle, white "A" text           │  │  │                                ││ │ │
│ │ │  ● B = #EF4444 circle, white "B" text           │  │  │   ESTIMATED SAVINGS            ││ │ │
│ │ │  ⛽ = custom SVG, color-coded by price:          │  │  │   #94A3B8 11px 500wt            ││ │ │
│ │ │    green  #4ADE80 (< avg - $0.20)               │  │  │                                ││ │ │
│ │ │    yellow #F59E0B (avg ± $0.20)                 │  │  │   ~ $241.50 saved               ││ │ │
│ │ │    red    #EF4444 (> avg + $0.20)               │  │  │   #4ADE80 24px 700 JetBrains   ││ │ │
│ │ │                                                 │  │  │                                ││ │ │
│ │ └─────────────────────────────────────────────────┘  │  │   vs stopping at nearest        ││ │ │
│ │                                                      │  │   stations along the route       ││ │ │
│ │                                                      │  │   #64748B 12px                   ││ │ │
│ │                                                      │  │                                ││ │ │
│ │                                                      │  │   ┌──────────────────────────┐ ││ │ │
│ │                                                      │  │   │████████████████░░░░░ 78% │ ││ │ │
│ │                                                      │  │   └──────────────────────────┘ ││ │ │
│ │                                                      │  │    bar bg: #2A2D3A              ││ │ │
│ │                                                      │  │    fill: gradient #7C3AED→blue  ││ │ │
│ │                                                      │  │    h: 8px, radius: 4px          ││ │ │
│ │                                                      │  │    "efficiency score" #64748B   ││ │ │
│ │                                                      │  │                                ││ │ │
│ │                                                      │  └────────────────────────────────┘│ │ │
│ │                                                      │   bg: #151821, border: 1px #2A2D3A│ │ │
│ │                                                      │                                    │ │ │
│ │                                                      └────────────────────────────────────┘ │ │
│ └──────────────────────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                                 │
│ (continued below — Journey Timeline, Breakdown Table, Fuel Gauge...)                            │
│                                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

### 3.6 Map Marker Popup (When User Clicks a Fuel Stop on Map)

```
┌───────────────────────────────────────────┐
│ bg: #1A1D27 | border: 1px solid #2A2D3A  │
│ radius: 8px | padding: 16px | width: 260px│
│ shadow: 0 4px 12px rgba(0,0,0,0.4)       │
│                                           │
│  ⛽  Shenandoah Truck Center              │
│  #F1F5F9 15px 600 Inter                   │
│                                           │
│  I-81, EXIT 273 & SR-703/SR-292           │
│  #94A3B8 12px Inter                       │
│                                           │
│  Mount Jackson, VA                        │
│  #CBD5E1 13px Inter                       │
│                                           │
│  ──────────────────────────── (#2A2D3A)   │
│                                           │
│  Price       $2.89/gal                    │
│  #94A3B8     #4ADE80 JetBrains 15px 600   │
│                                           │
│  Fill up     45.0 gallons                 │
│  #94A3B8     #F1F5F9 JetBrains 14px       │
│                                           │
│  Cost        $130.05                      │
│  #94A3B8     #F1F5F9 JetBrains 14px       │
│                                           │
│  Mile        290.5 from start             │
│  #94A3B8     #F1F5F9 JetBrains 14px       │
│                                           │
│  ┌─────────────────────────────────────┐  │
│  │  CHEAPEST   in next 200 miles       │  │
│  └─────────────────────────────────────┘  │
│   tag bg: #166534 | text: #4ADE80 | 11px  │
│   radius: 4px | padding: 4px 8px          │
│   (only shown if this is cheapest nearby) │
│                                           │
└───────────────────────────────────────────┘
      ▼  (popup arrow pointing to marker)
```

---

### 3.7 Journey Timeline Section (Full Width, Below Map)

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│ bg: #1A1D27 | border: 1px solid #2A2D3A | radius: 12px | padding: 24px | margin-bot: 24px     │
│                                                                                                 │
│  FUEL STOP PLAN                                                                                 │
│  #94A3B8 11px 500wt 0.08em spacing | border-bottom: 1px #2A2D3A | padding-bottom: 12px        │
│                                                                                                 │
│  ┌─────────────────────────────────────────────────────────────────────────────────────────────┐ │
│  │                                                                                             │ │
│  │  (horizontal scrollable container — overflow-x: auto)                                       │ │
│  │  (spacing between stops is proportional to actual miles between them)                       │ │
│  │                                                                                             │ │
│  │       290mi          330mi           430mi           430mi           340mi                   │ │
│  │   ┌──── gap ────┐┌──── gap ────┐┌──── gap ────┐┌──── gap ────┐┌──── gap ────┐              │ │
│  │                                                                                             │ │
│  │   ●━━━━━━━━━━━━⛽━━━━━━━━━━━━━⛽━━━━━━━━━━━━━━⛽━━━━━━━━━━━━━⛽━━━━━━━━━━━━━⛽━━━━━━━━●    │ │
│  │   │              │              │               │              │              │       │    │ │
│  │   A              1              2               3              4              5       B    │ │
│  │                                                                                             │ │
│  │   ┌────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐│ │
│  │   │        │  │            │  │            │  │            │  │            │  │            ││ │
│  │   │  START │  │ Mt Jackson │  │ Knoxville  │  │ Big Cabin  │  │ Amarillo   │  │ Barstow   ││ │
│  │   │        │  │ VA         │  │ TN         │  │ OK         │  │ TX         │  │ CA        ││ │
│  │   │  New   │  │            │  │            │  │            │  │            │  │           ││ │
│  │   │  York  │  │ Mile 290   │  │ Mile 620   │  │ Mile 1050  │  │ Mile 1480  │  │ Mile 2450 ││ │
│  │   │  NY    │  │            │  │            │  │            │  │            │  │           ││ │
│  │   │        │  │ $2.89/gal  │  │ $2.95/gal  │  │ $3.00/gal  │  │ $2.92/gal  │  │ $3.30/gal││ │
│  │   │ Mile 0 │  │ 45.0 gal   │  │ 50.0 gal   │  │ 50.0 gal   │  │ 50.0 gal   │  │ 35.0 gal ││ │
│  │   │        │  │ $130.05    │  │ $147.50    │  │ $150.00    │  │ $146.00    │  │ $115.50  ││ │
│  │   │        │  │            │  │            │  │            │  │            │  │           ││ │
│  │   └────────┘  └────────────┘  └────────────┘  └────────────┘  └────────────┘  └────────────┘│ │
│  │                                                                                    ┌────────┐│ │
│  │   card style:                                                                      │  END   ││ │
│  │   bg: #151821 | border: 1px #2A2D3A | radius: 8px | padding: 12px                 │  Los   ││ │
│  │   city: #F1F5F9 14px 600 | state: #94A3B8 12px                                    │ Angeles││ │
│  │   mile: #64748B 11px mono | price: #4ADE80 14px 600 mono                           │  CA    ││ │
│  │   gallons: #CBD5E1 12px mono | cost: #F1F5F9 13px 600 mono                         │ Mi2790 ││ │
│  │                                                                                    └────────┘│ │
│  │   Dot on line:                                                                              │ │
│  │   A = 12px circle, #4ADE80 fill (start)                                                     │ │
│  │   B = 12px circle, #EF4444 fill (end)                                                       │ │
│  │   ⛽ = 16px circle, #3B82F6 fill, white fuel icon inside                                     │ │
│  │   Line: 3px solid #2A2D3A (connecting all dots)                                              │ │
│  │   Active segment (already covered): #3B82F6 3px                                              │ │
│  │                                                                                             │ │
│  │   HOVER on stop card: border changes to #3B82F6, bg to #1E2231                              │ │
│  │   CLICK on stop card: map pans to that marker, popup opens, table row highlights            │ │
│  │                                                                                             │ │
│  └─────────────────────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

### 3.8 Detailed Breakdown Table (Full Width, Below Timeline)

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│ bg: #1A1D27 | border: 1px solid #2A2D3A | radius: 12px | padding: 24px | margin-bot: 24px     │
│                                                                                                 │
│  DETAILED BREAKDOWN                                                                             │
│  #94A3B8 11px 500wt 0.08em | border-bottom: 1px #2A2D3A | padding-bottom: 12px                │
│                                                                                                 │
│  ┌─────┬────────────────────────┬──────────────┬──────────────┬──────────┬──────────┬─────────┐ │
│  │  #  │  STATION               │  LOCATION    │  PRICE       │  GALLONS │  COST    │  TANK   │ │
│  │     │  #94A3B8 11px 500      │  #94A3B8     │  #94A3B8     │  #94A3B8 │  #94A3B8 │  LEVEL  │ │
│  ├─────┼────────────────────────┼──────────────┼──────────────┼──────────┼──────────┼─────────┤ │
│  │     │                        │              │              │          │          │         │ │
│  │     │  Shenandoah Truck      │  Mt Jackson  │  $2.89       │          │          │  After  │ │
│  │  1  │  Center                │  VA          │              │  45.0    │  $130.05 │  refuel │ │
│  │     │  #F1F5F9 14px 500      │  #CBD5E1     │  #4ADE80     │  #F1F5F9 │  #F1F5F9 │         │ │
│  │     │                        │  #94A3B8     │  JetBrains   │  mono    │  mono    │  ██████ │ │
│  │     │  I-81, EXIT 273        │              │  15px 600    │  14px    │  14px    │  ██████ │ │
│  │     │  #64748B 12px          │  Mile 290    │              │          │          │  ██████ │ │
│  │     │                        │  #64748B     │  ●●○○○       │          │          │  ░░░░░░ │ │
│  │     │  ┌──────────┐          │  11px mono   │  price dots  │          │          │  ░░░░░░ │ │
│  │     │  │ CHEAPEST │          │              │  (see below) │          │          │  42 gal │ │
│  │     │  └──────────┘          │              │              │          │          │  #94A3B8│ │
│  │     │  tag: bg #166534       │              │              │          │          │         │ │
│  │     │  text #4ADE80 11px     │              │              │          │          │  bar:   │ │
│  │     │                        │              │              │          │          │  h: 40px│ │
│  │     │                        │              │              │          │          │  w: 60px│ │
│  │     │                        │              │              │          │          │  bg:    │ │
│  │     │                        │              │              │          │          │  #2A2D3A│ │
│  │     │                        │              │              │          │          │  fill:  │ │
│  │     │                        │              │              │          │          │  #3B82F6│ │
│  ├─────┼────────────────────────┼──────────────┼──────────────┼──────────┼──────────┼─────────┤ │
│  │     │                        │              │              │          │          │         │ │
│  │  2  │  Circle K #2612042    │  Knoxville   │  $2.95       │  50.0    │  $147.50 │  ██████ │ │
│  │     │                        │  TN          │  ●●○○○       │          │          │  ██████ │ │
│  │     │  (same layout pattern  │  Mile 620    │              │          │          │  ██████ │ │
│  │     │   as row 1)            │              │              │          │          │  ░░░░░░ │ │
│  │     │                        │              │              │          │          │  50 gal │ │
│  │     │                        │              │              │          │          │         │ │
│  ├─────┼────────────────────────┼──────────────┼──────────────┼──────────┼──────────┼─────────┤ │
│  │     │                        │              │              │          │          │         │ │
│  │  3  │  Woodshed of           │  Big Cabin   │  $3.00       │  50.0    │  $150.00 │  ██████ │ │
│  │     │  Big Cabin              │  OK          │  ●●●○○       │          │          │  ██████ │ │
│  │     │                        │  Mile 1050   │  (yellow)    │          │          │  ░░░░░░ │ │
│  │     │                        │              │              │          │          │  25 gal │ │
│  │     │                        │              │              │          │          │         │ │
│  ├─────┼────────────────────────┼──────────────┼──────────────┼──────────┼──────────┼─────────┤ │
│  │     │                        │              │              │          │          │         │ │
│  │  4  │  Love's #455          │  Amarillo    │  $2.92       │  50.0    │  $146.00 │  ██████ │ │
│  │     │                        │  TX          │  ●●○○○       │          │          │  ██████ │ │
│  │     │                        │  Mile 1480   │  (green)     │          │          │  ░░░░░░ │ │
│  │     │                        │              │              │          │          │  20 gal │ │
│  │     │                        │              │              │          │          │         │ │
│  ├─────┼────────────────────────┼──────────────┼──────────────┼──────────┼──────────┼─────────┤ │
│  │     │                        │              │              │          │          │         │ │
│  │  5  │  Pilot #1243          │  Barstow     │  $3.30       │  35.0    │  $115.50 │  ██████ │ │
│  │     │                        │  CA          │  ●●●●○       │          │          │  ██████ │ │
│  │     │                        │  Mile 2450   │  (amber)     │          │          │  ██████ │ │
│  │     │                        │              │              │          │          │  ██████ │ │
│  │     │                        │              │              │          │          │  ██████ │ │
│  │     │                        │              │              │          │          │  ██████ │ │
│  │     │                        │              │              │          │          │  ░░░░░░ │ │
│  │     │                        │              │              │          │          │  48 gal │ │
│  │     │                        │              │              │          │          │         │ │
│  ├─────┴────────────────────────┴──────────────┼──────────────┼──────────┼──────────┼─────────┤ │
│  │                                             │              │          │          │         │ │
│  │                              TOTAL          │   avg $3.07  │  280.0   │  $858.50 │         │ │
│  │                              #F1F5F9 14px   │   #94A3B8    │  #F1F5F9 │  #4ADE80 │         │ │
│  │                              600 weight     │   12px       │  600     │  18px    │         │ │
│  │                                             │              │          │  700 wt  │         │ │
│  │                                             │              │          │  mono    │         │ │
│  └─────────────────────────────────────────────┴──────────────┴──────────┴──────────┴─────────┘ │
│                                                                                                 │
│  TABLE STYLES:                                                                                  │
│  Header row: bg #151821 | text #94A3B8 11px 500 uppercase 0.08em | padding 12px 16px           │
│  Data rows: bg transparent | border-bottom 1px #2A2D3A | padding 16px                          │
│  Hover row: bg #1E2231 | left-border 3px #3B82F6 (highlight indicator)                         │
│  Active row: bg #1E2231 | left-border 3px #4ADE80                                              │
│  Total row: bg #151821 | border-top 2px #2A2D3A | sticky bottom                               │
│                                                                                                 │
│  PRICE DOTS LEGEND:                                                                             │
│  ●●○○○  = very cheap  (#4ADE80 filled, #2A2D3A empty)  < $3.00                                │
│  ●●●○○  = moderate    (#F59E0B filled, #2A2D3A empty)  $3.00 - $3.30                          │
│  ●●●●○  = expensive   (#EF4444 filled, #2A2D3A empty)  $3.30 - $3.60                          │
│  ●●●●●  = very pricey (#EF4444 filled)                  > $3.60                                │
│  dot size: 6px circles, gap 3px                                                                │
│                                                                                                 │
│  TANK LEVEL MINI-BAR:                                                                           │
│  Container: 60px wide, 40px tall, bg #2A2D3A, radius 4px                                       │
│  Fill: from bottom, #3B82F6, height proportional to gallons/50                                 │
│  If < 10 gal: fill color changes to #EF4444 (danger)                                          │
│  If > 40 gal: fill color changes to #4ADE80 (full)                                            │
│  Number below bar: gallon count, #94A3B8 11px mono                                             │
│                                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

### 3.9 Fuel Gauge Chart (Full Width, Below Table)

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│ bg: #1A1D27 | border: 1px solid #2A2D3A | radius: 12px | padding: 24px | margin-bot: 24px     │
│                                                                                                 │
│  FUEL LEVEL THROUGHOUT YOUR TRIP                                                                │
│  #94A3B8 11px 500wt 0.08em | border-bottom: 1px #2A2D3A | padding-bottom: 12px                │
│                                                                                                 │
│  ┌─────────────────────────────────────────────────────────────────────────────────────────────┐ │
│  │  SVG Chart Area — width: 100%, height: 200px                                               │ │
│  │                                                                                             │ │
│  │                                                                                             │ │
│  │  50 gal ┤  ██                       ████                      ████                          │ │
│  │         │  ██ ╲                     ████ ╲                    ████ ╲                         │ │
│  │         │  ██   ╲                   ████   ╲                  ████   ╲                       │ │
│  │  40 gal ┤  ██     ╲                ████     ╲               ████     ╲                      │ │
│  │         │  ██       ╲              ████       ╲             ████       ╲                     │ │
│  │         │  ██         ╲            ████         ╲           ████         ╲                   │ │
│  │  30 gal ┤  ██           ╲         ████           ╲        ████           ╲                  │ │
│  │         │  ██             ╲       ████             ╲      ████             ╲                 │ │
│  │         │  ██               ╲     ████               ╲   ████               ╲████           │ │
│  │  20 gal ┤  ██                 ╲  ████                  ╲ ████                 ████           │ │
│  │         │  ██                  ╲ ████                    █████                  ████          │ │
│  │  ───────┤──██───────────────────╳████─────────────────────████──────────────────████──────── │ │
│  │  10 gal ┤  ██                    ████                     ████                  ████         │ │
│  │         │  ██                     ████                     ████                   ████        │ │
│  │   5 gal ┤  ██                      ⛽                      ⛽                     ████       │ │
│  │  ▓▓▓▓▓▓▓▓▓██▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓████▓▓▓▓▓│ │
│  │   0 gal ┤                                                                         ⛽  ●    │ │
│  │         └──┬────────────┬────────────┬────────────┬────────────┬────────────┬────────┬──┤    │ │
│  │          Mile 0       Mile 500     Mile 1000    Mile 1500    Mile 2000    Mile 2500  2790    │ │
│  │            A            ⛽1           ⛽2           ⛽3           ⛽4          ⛽5     B       │ │
│  │                                                                                             │ │
│  │  CHART STYLES:                                                                              │ │
│  │                                                                                             │ │
│  │  Line: 2px stroke, #3B82F6 (blue)                                                           │ │
│  │  Fill under line: rgba(59,130,246,0.1) (subtle blue tint)                                   │ │
│  │                                                                                             │ │
│  │  Red danger zone: 0-5 gal area filled with rgba(239,68,68,0.1)                              │ │
│  │  Red dashed line at 5 gal mark: stroke-dasharray 4,4, #EF4444 0.5 opacity                  │ │
│  │  Label "DANGER ZONE" in red, 10px, at left edge of red band                                │ │
│  │                                                                                             │ │
│  │  Green comfort zone: above 25 gal                                                           │ │
│  │  Green dashed line at 25 gal: stroke-dasharray 4,4, #4ADE80 0.3 opacity                    │ │
│  │                                                                                             │ │
│  │  Refuel spike: vertical line at each stop, #4ADE80, 1px dashed                              │ │
│  │  Fuel pump icon (⛽) at each stop point on x-axis, 14px                                      │ │
│  │                                                                                             │ │
│  │  Y-axis labels: #64748B 11px mono, every 10 gal                                            │ │
│  │  X-axis labels: #64748B 11px mono, mile markers                                            │ │
│  │  Grid lines: #2A2D3A 0.5px, horizontal only                                                │ │
│  │                                                                                             │ │
│  │  HOVER TOOLTIP (when user hovers over any point on the line):                               │ │
│  │  ┌────────────────────────────┐                                                             │ │
│  │  │  Mile 435                  │                                                             │ │
│  │  │  Fuel: 6.5 gal (65 mi)    │                                                             │ │
│  │  │  Next stop: 185 mi away   │                                                             │ │
│  │  └────────────────────────────┘                                                             │ │
│  │  bg: #1A1D27, border: #2A2D3A, radius 6px, padding 8px 12px                                │ │
│  │  Vertical crosshair line: #94A3B8, 1px dashed                                              │ │
│  │  Dot on line: 6px circle #3B82F6 fill, 2px white stroke                                    │ │
│  │                                                                                             │ │
│  └─────────────────────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                                 │
│  ┌──────────────────────────────────────────────────────────────────────────────────────────┐    │
│  │  LEGEND                                                                                  │    │
│  │                                                                                          │    │
│  │  ── #3B82F6 ──  Fuel level     ▓▓ #EF4444 ▓▓  Danger zone (< 5 gal)                     │    │
│  │  - - #4ADE80 -  Refuel point   ── #4ADE80 ──  Comfort line (25 gal)                      │    │
│  │                                                                                          │    │
│  │  12px Inter, #94A3B8, flex row, gap 24px, justify center                                 │    │
│  └──────────────────────────────────────────────────────────────────────────────────────────┘    │
│                                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

### 3.10 Footer

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│  border-top: 1px solid #2A2D3A | padding: 16px 48px | margin-top: 32px                        │
│                                                                                                 │
│   Spotter v1.0   │   Data: OPIS Fuel Prices   │   Routing: OpenRouteService   │   Map: OSM     │
│                                                                                                 │
│   #64748B 12px Inter | separator: #2A2D3A | text-align: center                                 │
│                                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 4. Responsive Wireframes

### 4.1 Tablet (768px — 1024px)

```
┌────────────────────────────────────────────────────┐
│  ⛽ S P O T T E R       Fuel Route Optimizer       │
├────────────────────────────────────────────────────┤
│                                                    │
│  FROM  ┌──────────────────────────────────────┐    │
│        │ 📍 New York, NY                      │    │
│        └──────────────────────────────────────┘    │
│                        ▼                           │
│  TO    ┌──────────────────────────────────────┐    │
│        │ 📍 Los Angeles, CA                   │    │
│        └──────────────────────────────────────┘    │
│                                                    │
│        ┌──────────────────────────────────────┐    │
│        │      ⚡ FIND OPTIMAL ROUTE           │    │
│        └──────────────────────────────────────┘    │
│        (button stretches full width)               │
│                                                    │
├────────────────────────────────────────────────────┤
│                                                    │
│  ┌──────────────────────────────────────────────┐  │
│  │                                              │  │
│  │              MAP (full width)                │  │
│  │              min-height: 400px               │  │
│  │                                              │  │
│  │  ●A═══⛽1═══⛽2═══⛽3═══⛽4═══⛽5═══●B       │  │
│  │                                              │  │
│  └──────────────────────────────────────────────┘  │
│                                                    │
├────────────────────────────────────────────────────┤
│                                                    │
│  ┌──────────────────────┐ ┌──────────────────────┐ │
│  │  TRIP SUMMARY        │ │  TOTAL COST          │ │
│  │                      │ │                      │ │
│  │  📏 2,790 mi         │ │  $ 858.50            │ │
│  │  ⏱️ 40h 12m          │ │  280.0 gal           │ │
│  │  ⛽ 5 stops          │ │  avg $3.07/gal       │ │
│  └──────────────────────┘ └──────────────────────┘ │
│  (2-column grid, 50/50)                            │
│                                                    │
├────────────────────────────────────────────────────┤
│                                                    │
│  JOURNEY TIMELINE (horizontal scroll)              │
│  ●━━━━⛽━━━━⛽━━━━⛽━━━━⛽━━━━⛽━━━━●              │
│  (same as desktop, scrollable)                     │
│                                                    │
├────────────────────────────────────────────────────┤
│                                                    │
│  BREAKDOWN TABLE (horizontal scroll for overflow)  │
│  ┌────┬──────────┬────────┬───────┬──────┬──────┐  │
│  │ #  │ Station  │ Loc    │ Price │ Gal  │ Cost │  │
│  ├────┼──────────┼────────┼───────┼──────┼──────┤  │
│  │ 1  │ Shenan.. │ VA     │ $2.89 │ 45.0 │ $130 │  │
│  │ 2  │ Circle K │ TN     │ $2.95 │ 50.0 │ $147 │  │
│  │ .. │          │        │       │      │      │  │
│  └────┴──────────┴────────┴───────┴──────┴──────┘  │
│  (Tank Level column hidden on tablet)              │
│                                                    │
├────────────────────────────────────────────────────┤
│  FUEL GAUGE CHART (full width, h: 180px)           │
├────────────────────────────────────────────────────┤
│  Footer                                            │
└────────────────────────────────────────────────────┘
```

### 4.2 Mobile (< 768px)

```
┌──────────────────────────────────┐
│  ⛽ SPOTTER                      │
├──────────────────────────────────┤
│                                  │
│  FROM                            │
│  ┌──────────────────────────┐    │
│  │ 📍 New York, NY          │    │
│  └──────────────────────────┘    │
│              ▼                   │
│  TO                              │
│  ┌──────────────────────────┐    │
│  │ 📍 Los Angeles, CA       │    │
│  └──────────────────────────┘    │
│                                  │
│  ┌──────────────────────────┐    │
│  │  ⚡ FIND OPTIMAL ROUTE  │    │
│  └──────────────────────────┘    │
│  (full width button)             │
│                                  │
├──────────────────────────────────┤
│                                  │
│  ┌────────────────────────────┐  │
│  │                            │  │
│  │       MAP                  │  │
│  │       (full width)         │  │
│  │       min-height: 300px    │  │
│  │                            │  │
│  └────────────────────────────┘  │
│                                  │
├──────────────────────────────────┤
│                                  │
│  ┌────────────────────────────┐  │
│  │  TRIP SUMMARY              │  │
│  │                            │  │
│  │  2,790 mi  •  40h  •  5   │  │
│  │  distance    time   stops  │  │
│  │                            │  │
│  │  ┌──────────────────────┐  │  │
│  │  │  TOTAL COST          │  │  │
│  │  │  $ 858.50            │  │  │
│  │  │  280 gal, $3.07 avg  │  │  │
│  │  └──────────────────────┘  │  │
│  │                            │  │
│  │  Savings: ~$241.50 saved   │  │
│  │                            │  │
│  └────────────────────────────┘  │
│                                  │
├──────────────────────────────────┤
│  JOURNEY TIMELINE (h-scroll)     │
│  ●━━⛽━━⛽━━⛽━━⛽━━⛽━━●        │
├──────────────────────────────────┤
│                                  │
│  FUEL STOPS  (card layout)       │
│                                  │
│  ┌────────────────────────────┐  │
│  │                            │  │
│  │  1  Shenandoah Truck Ctr   │  │
│  │     Mt Jackson, VA         │  │
│  │     ────────────────────── │  │
│  │                            │  │
│  │     Price     $2.89/gal    │  │
│  │     Gallons   45.0         │  │
│  │     Cost      $130.05      │  │
│  │     Mile      290          │  │
│  │                            │  │
│  │     ●●○○○ cheap            │  │
│  │                            │  │
│  │     Tank: ████████░░ 42gal │  │
│  │                            │  │
│  └────────────────────────────┘  │
│                                  │
│  ┌────────────────────────────┐  │
│  │                            │  │
│  │  2  Circle K #2612042      │  │
│  │     Knoxville, TN          │  │
│  │     ────────────────────── │  │
│  │                            │  │
│  │     Price     $2.95/gal    │  │
│  │     Gallons   50.0         │  │
│  │     Cost      $147.50      │  │
│  │     Mile      620          │  │
│  │                            │  │
│  │     ●●○○○ cheap            │  │
│  │                            │  │
│  │     Tank: ██████████ 50gal │  │
│  │                            │  │
│  └────────────────────────────┘  │
│                                  │
│  ┌────────────────────────────┐  │
│  │  3  Woodshed, Big Cabin OK │  │
│  │     ...                    │  │
│  └────────────────────────────┘  │
│                                  │
│  ┌────────────────────────────┐  │
│  │  4  Love's, Amarillo TX    │  │
│  │     ...                    │  │
│  └────────────────────────────┘  │
│                                  │
│  ┌────────────────────────────┐  │
│  │  5  Pilot, Barstow CA     │  │
│  │     ...                    │  │
│  └────────────────────────────┘  │
│                                  │
│  ┌────────────────────────────┐  │
│  │  TOTAL                     │  │
│  │                            │  │
│  │  280.0 gal   $ 858.50     │  │
│  │  avg $3.07/gal             │  │
│  └────────────────────────────┘  │
│                                  │
│  card styles:                    │
│  bg: #1A1D27                     │
│  border: 1px #2A2D3A             │
│  radius: 8px                     │
│  padding: 16px                   │
│  margin-bottom: 12px             │
│  tap on card: highlight on map   │
│                                  │
├──────────────────────────────────┤
│  FUEL GAUGE (h: 150px)           │
│  (simplified — no y-axis labels, │
│   just the line + danger zone)   │
├──────────────────────────────────┤
│  Spotter v1.0 | OPIS | ORS      │
└──────────────────────────────────┘
```

---

## 5. Micro-Interactions & Animations

### 5.1 Button States

```
 DEFAULT:
 ┌─────────────────────────────┐
 │   ⚡ FIND OPTIMAL ROUTE     │   bg: gradient #4ADE80→#22C55E
 └─────────────────────────────┘   shadow: 0 0 0 rgba(0,0,0,0)
                                    transition: all 0.2s ease

 HOVER:
 ┌─────────────────────────────┐
 │   ⚡ FIND OPTIMAL ROUTE     │   brightness: 1.1
 └─────────────────────────────┘   shadow: 0 0 20px rgba(74,222,128,0.3)
                                    cursor: pointer
                                    transform: translateY(-1px)

 ACTIVE (pressed):
 ┌─────────────────────────────┐
 │   ⚡ FIND OPTIMAL ROUTE     │   brightness: 0.95
 └─────────────────────────────┘   transform: translateY(0)
                                    shadow: none

 LOADING:
 ┌─────────────────────────────┐
 │   ◠  CALCULATING...         │   bg: #166534 (dark green)
 └─────────────────────────────┘   opacity: 0.8
                                    cursor: not-allowed
                                    spinner: CSS rotate animation 1s linear infinite

 DISABLED (no input):
 ┌─────────────────────────────┐
 │   ⚡ FIND OPTIMAL ROUTE     │   opacity: 0.4
 └─────────────────────────────┘   cursor: not-allowed
```

### 5.2 Table Row Interactions

```
 DEFAULT ROW:
 ┌──────────────────────────────────────────────────────────┐
 │  1  │  Shenandoah Truck Center  │  $2.89  │  45.0  │    │   bg: transparent
 └──────────────────────────────────────────────────────────┘   border-left: 3px transparent

 HOVER ROW:
 ┌──────────────────────────────────────────────────────────┐
 ▌  1  │  Shenandoah Truck Center  │  $2.89  │  45.0  │    │   bg: #1E2231
 └──────────────────────────────────────────────────────────┘   border-left: 3px #3B82F6
                                                                 transition: all 0.15s ease
                                                                 cursor: pointer
                                                                 → map marker PULSES (scale 1→1.3→1)

 ACTIVE/SELECTED ROW:
 ┌──────────────────────────────────────────────────────────┐
 ▌  1  │  Shenandoah Truck Center  │  $2.89  │  45.0  │    │   bg: #1E2231
 └──────────────────────────────────────────────────────────┘   border-left: 3px #4ADE80
                                                                 → map PANS to marker
                                                                 → marker POPUP opens
                                                                 → timeline stop HIGHLIGHTS
```

### 5.3 Result Section Animations

```
 RESULTS LOAD SEQUENCE (staggered fade-in):

 Time 0.0s:  Search card stays visible
 Time 0.1s:  Map container fades in (opacity 0→1, translateY 20→0, 0.4s ease)
 Time 0.2s:  Summary panel fades in
 Time 0.3s:  Map tiles load, route draws progressively (polyline animation)
 Time 0.5s:  Markers drop in one by one (scale 0→1, bounce ease)
 Time 0.6s:  Journey timeline fades in, line draws left-to-right
 Time 0.7s:  Table rows fade in one by one (staggered 50ms each)
 Time 0.9s:  Fuel gauge chart line draws (SVG path animation, stroke-dashoffset)
 Time 1.0s:  Total cost number COUNTS UP from $0.00 to $858.50 (1s duration)
 Time 1.0s:  Savings number counts up from $0 to $241.50
```

### 5.4 Map Marker Hover Animation

```
 DEFAULT:         HOVER:             CLICK:
    ⛽               ⛽                 ⛽
   32px            38px              32px
                 scale(1.2)        → popup opens
                 shadow glow       → bounce animation
                 0.2s ease
```

### 5.5 Timeline Stop Hover

```
 DEFAULT card:                    HOVER card:
 ┌────────────┐                  ┌────────────┐
 │ Mt Jackson │                  │ Mt Jackson │
 │ VA         │   ───────▶       │ VA         │
 │ Mile 290   │                  │ Mile 290   │
 │ $2.89/gal  │                  │ $2.89/gal  │
 └────────────┘                  └────────────┘
  border: #2A2D3A                 border: #3B82F6
  bg: #151821                     bg: #1E2231
                                  transform: translateY(-4px)
                                  shadow: 0 4px 12px rgba(0,0,0,0.3)
                                  transition: 0.2s ease
```

---

## 6. Component Specifications — CSS Reference

### 6.1 Input Field

```css
/* SPEC:
   Width: 100% of container (flex: 1)
   Height: 48px
   Background: #0F1117
   Border: 1px solid #2A2D3A
   Border-radius: 8px
   Padding: 0 16px 0 40px (left space for icon)
   Font: 14px Inter, #F1F5F9
   Placeholder: #64748B

   Focus:
   Border: 1px solid #3B82F6
   Box-shadow: 0 0 0 3px rgba(59,130,246,0.4)
   Background: #1E2231

   Icon (📍):
   Position: absolute, left 12px, center vertical
   Color: #64748B → #3B82F6 on focus
   Size: 16px
*/
```

### 6.2 Card Component

```css
/* SPEC:
   Background: #1A1D27
   Border: 1px solid #2A2D3A
   Border-radius: 12px
   Padding: 24px
   Margin-bottom: 24px

   Section title inside card:
   Color: #94A3B8
   Font: 11px Inter, weight 500
   Letter-spacing: 0.08em
   Text-transform: uppercase
   Border-bottom: 1px solid #2A2D3A
   Padding-bottom: 12px
   Margin-bottom: 16px
*/
```

### 6.3 Stat Card (inner card within summary)

```css
/* SPEC:
   Background: #151821
   Border: 1px solid #2A2D3A
   Border-radius: 8px
   Padding: 16px

   For Total Cost card specifically:
   Border: 1px solid #166534 (green tint)

   Label: #94A3B8, 11px, uppercase, 500 weight
   Value: #F1F5F9, JetBrains Mono
   Big value: #4ADE80, 36px, 700 weight (total cost)
   Sub-value: #94A3B8, 13px JetBrains Mono
*/
```

---

## 7. Interactive Behaviors — Full Matrix

| User Action | Map Response | Table Response | Timeline Response | Chart Response |
|------------|-------------|----------------|-------------------|----------------|
| Click map marker | Popup opens | Row highlights (green left border) | Stop card gets blue border | Vertical line at that mile |
| Click table row | Pan + zoom to marker, popup opens | Row gets green left border | Stop card gets blue border | Vertical line at that mile |
| Click timeline stop | Pan + zoom to marker, popup opens | Row highlights + scrolls into view | Stop card gets blue border, scale up | Vertical line at that mile |
| Hover table row | Marker pulses (scale animation) | Row bg changes to #1E2231 | Stop card border lightens | — |
| Hover timeline stop | Marker pulses | Row bg changes | Card lifts up 4px, shadow appears | — |
| Hover chart line | — | — | — | Tooltip shows mile + fuel level |
| Click CTA button | Clears old markers | Clears old rows | Clears old stops | Clears old chart |
| New search submitted | New route draws | New rows populate | New stops populate | New chart draws |

---

## 8. File Structure (Frontend)

```
api/
|-- templates/
|   |-- api/
|       |-- base.html              # <head>, fonts, CDN links, nav, footer
|       |-- index.html             # Main page (extends base)
|       |-- components/
|           |-- search_bar.html    # FROM/TO inputs + CTA button
|           |-- map_panel.html     # Leaflet container + marker templates
|           |-- trip_summary.html  # Stats + total cost + savings
|           |-- timeline.html      # Horizontal journey strip
|           |-- breakdown.html     # Table + mobile cards
|           |-- fuel_gauge.html    # SVG chart container
|           |-- loading.html       # Step-by-step loading overlay
|           |-- error.html         # Error banner template
|           |-- hero.html          # Landing page hero section
|-- static/
    |-- api/
        |-- css/
        |   |-- style.css          # All styles (~500 lines)
        |-- js/
        |   |-- app.js             # Main logic, fetch, render
        |   |-- map.js             # Leaflet init, markers, popups
        |   |-- chart.js           # SVG fuel gauge
        |   |-- animations.js      # Fade-in, count-up, stagger
        |-- img/
            |-- marker-start.svg   # Green "A" circle
            |-- marker-end.svg     # Red "B" circle
            |-- marker-cheap.svg   # Green fuel pump
            |-- marker-mid.svg     # Yellow fuel pump
            |-- marker-pricey.svg  # Red fuel pump
```

---

## 9. Key Libraries (All Free, No API Keys for Frontend)

| Library | CDN | Purpose |
|---------|-----|---------|
| Leaflet.js 1.9 | unpkg.com/leaflet@1.9 | Interactive map |
| CartoDB Dark Matter | basemaps.cartocdn.com/dark_all | Dark map tiles |
| Inter Font | fonts.googleapis.com | UI typography |
| JetBrains Mono | fonts.googleapis.com | Monospace for prices/numbers |

**No npm. No build step. No Node.js. No React.**
Pure Django templates + vanilla JS/CSS via CDN. Clean and simple.
