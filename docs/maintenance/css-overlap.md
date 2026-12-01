# CSS overlap inventory

Baseline: main `a59c05e7b22963badeb31fc6ae3f66eb80437b66` before the tile shadow change. The shared shell loads `app.css` before injected `console.css`; `/register` does not receive the injected console sheet. Inline styles, other sheets and page-specific stylesheet loading must be examined separately before removing a rule.

To reproduce the full read-only JSON inventory, from the repository root:

```sh
python -m pip install -r scripts/requirements-css-audit.txt
python scripts/report_css_overlap.py > css-overlap.json
```

Pass stylesheet paths as arguments to select a different set or load order. The report contains each repeated exact selector component, every matching rule in source order, its file and line, the complete nested at-rule context (including media, supports and named or anonymous layers), and declaration order, values and `!important`. It also lists at-rule statements and blocks in encounter order, including layer-order statements and imports. Selector groups split only on top-level commas. It does not resolve imports, layers, selector specificity, DOM matching, shorthand expansion, custom properties, runtime changes or the computed cascade; order is the supplied sheet order, not proof of actual page inclusion. Inspect all of these before changing CSS. A parse error aborts the report rather than silently dropping it.

The baseline contains **497 repeated exact selector components** across the supplied two sheets, including repeats in different media contexts; this is a candidate inventory, not 497 redundant rules. No `@layer` or `@import` directives occur in these sheets at this baseline. Examples that must not be treated as equivalent:

- `#start-all-recording` and `#stop-all-recording`: app.css lines 1057/1064 set normal shadows; console.css lines 249/250 set `none !important`, while lines 4233/4250 later set colored shadows with the same priority. Removing the latter based on selector repetition would change controls.
- `.global-buttons`: app.css line 1637 changes direction below 900px; console.css lines 248 and 339 set a grid and one-column layout below 700px, and line 4108 changes surface styling. Repeated selector text spans different conditions and properties.
- `body.page-recording #sys-dashboard .tile`: console.css lines 239 and 4765 both set `box-shadow: none !important` without a conditional context. The latter has the same selector, layer and priority and always follows the earlier declaration, so the earlier shadow cannot win. The earlier rule’s sizing, padding and radius remain; the `:hover` selector at line 240 has greater specificity and remains. Mobile rules at lines 3524 and 4980 affect sizing and radius and remain.

The narrow change removes only the earlier repeated tile shadow declaration. `tile-shadow-css-parity.spec.ts` compares baseline and candidate screenshots and computed styles on eight legacy pages at 1440px and 360px, tests hovered recording tiles, keyboard-operated recording controls and Korean font fallback using synthetic data. It is evidence for those rendered states, not a proof for every browser, extension or user stylesheet.
