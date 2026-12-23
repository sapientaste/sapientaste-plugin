# Onboarding

Opened from `sapientaste:design` only when its step or case comes up. Where SKILL.md says something different, SKILL.md wins.

### Step 8b — Onboarding (when the job has one). Do all of items 1–8; each is a check in step 10.
Fewer than 3 close onboarding references → step 3b (neighbouring niches); no internet search without a step 11 trigger.
1. Teach the app's ONE core action by letting the person do it once (tap to water, check off, send) on a real-looking
   sample. Never a slide that only describes it. The step's button stays grey until they do it.
2. Motion: `get_craft` with `name=motion-picks-transitions` and `section=MP-009`. Build its ORDER and its persistent
   button. Do NOT build its headline unfold (stacked lines) or its word blur-swap unless the person asks for them:
   art appears first (fade + scale 0.94 → 1) → the headline appears as ONE block (fade + 6 pt rise, 0.3 s ease-out)
   → the body the same way →
   the ONE button. The button persists across steps; its label cross-fades (0.17 s); it greys (fill `surface`, label
   `ink3`) while the step is not done yet. Old step content clears in 0.17 s.
3. Choices the person makes travel into the next screen: picked items fly from their tiles into their place on Home
   (0.45 s spring, bounce 0.1, 0.05 s apart). Read each tile's and each target's global frame
   (`onGeometryChange`) and animate a copy in an overlay; hide the target until the copy lands. Reduce Motion: cross-fade.
4. Pickers show the real items (art + name in tiles), never text chips only. All options fit above the pinned button
   at the default text size (use more columns before scrolling).
5. Nothing is cut off: art fits whole with ≥ 16 pt of room; at accessibility text sizes the button moves to the end
   of the content (not pinned), so it never covers text.
6. At most 3 steps before the app. Every answer is used on the next screen.
7. No shift between steps: the art slot, title, body and button sit at the same y on consecutive steps (reserve space
   for the longest state, for example 2 body lines). Steps cross-fade in place (0.25 s); no layout spring, no slide.
   CHECK: screenshot two consecutive steps and measure the title's y: the difference is 0 pt. Go back: no jump.
8. "Skip" (when a step can be skipped) sits top-right in the nav row, as a text button `ink2`, 17 pt, tap area
   ≥ 44 × 44 pt, at the same x and y on every step. Never under or beside the pinned button. Exception: the person or
   an anchor's measured layout puts it elsewhere; write the anchor in the profile. If unsure: top-right.
   CHECK (first-try id N10): on each step's capture, Skip's top is inside the nav row (above the art slot) and its
   tap area is ≥ 44 pt tall.
