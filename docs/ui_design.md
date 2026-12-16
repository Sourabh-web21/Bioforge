# Biotech workbench design and sources

The interface uses a restrained botanical palette, a persistent tool rail, readable contrast, compact research panels, clear input/output hierarchy, and warm product-pathway accents. The purpose is to help a beginner understand what each input controls while retaining the exact model units and evidence limits.

## Applied design guidance

The installed game-ui-ux skill was applied selectively for responsive containers, safe layout, event-driven display updates, focus management, non-color-only meaning, and accessible text. Its installed version was last verified 2026-11-11; game-engine-specific widget and controller instructions were not transplanted into a browser application. The installed threejs-scene-setup skill guided the renderer, resize behavior, orbit controls, bounded pixel ratio, Timer animation loop, resource disposal and context-recovery verification.

Current primary accessibility guidance was checked on 2026-12-16:

- [W3C WCAG 2.2 minimum text contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html): sufficient text/background contrast; automated findings were corrected.
- [W3C WCAG 2.2 minimum target size](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html): usable targets or sufficient spacing; primary actions use comfortable touch sizes.
- [W3C form instructions](https://www.w3.org/WAI/tutorials/forms/instructions/): explanatory labels and associated descriptions; units remain visible.
- [Three.js documentation](https://threejs.org/docs/): the 3D implementation is pinned to locally vendored version 0.187.0 with MIT attribution and checksums.

Automated checks use axe-core 4.14.1, retrieved from the current npm release, with its license and checksum manifest under tests/assets. These checks are not a full human accessibility audit or a certification.

## Understanding and interaction

The workbench introduces a three-step flow: set nutrient caps and a goal, execute the model, then inspect and save evidence. Help is available on demand through a focus-contained native dialog with quick-start, units, biology, map, uncertainty and image-credit topics. Escape closes it and focus returns to the initiating control. The starting-scenario action loads inputs and leaves execution to the user.

Glucose and oxygen are rate caps, not concentrations or percentages. Growth retention is defined relative to maximum growth under the same medium/knockouts. The reporter predictor explains that promoter codes are identities and fluorescence is not titer. Errors and nonoptimal solves are visible. Numerical output fields point to executed records.

The 3D map uses spheres for metabolites and octahedra for reactions, pathway colors, directional connections and visual particles for active flux. It has orbit, zoom, reset, pause and flux-color controls. A keyboard reaction selector supplies an alternative to pointer-only 3D inspection. Coordinates do not encode physical cell architecture; animation speed is not molecular velocity. Some currency cofactors and most of the complete network are omitted visually, with equations and all fluxes retained in downloads.

## Internet imagery and attribution

Images were downloaded only after their reuse terms were verified from their primary image pages. Original source bytes are preserved. CSS crops and gradient overlays provide layout and readability; no source image is represented as an observed Bioforge experiment or the exact experimental clone.

| Image | Credit and year | Source and license | Use |
|---|---|---|---|
| Saccharomyces cerevisiae SEM | Mogana Das Murtey and Patchamuthu Ramasamy, 2016 | [Wikimedia Commons source](https://commons.wikimedia.org/wiki/File:Saccharomyces_cerevisiae_SEM.jpg), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) | Organism-reference hero with cropping and gradient overlays |
| Saccharomyces cerevisiae photomicrograph, 900X, PHIL 16299 | CDC / Dr. Hardin, 1965 | [CDC Public Health Image Library](https://wwwn.cdc.gov/PHIL/Details.aspx?pid=16299), public domain with source attribution | Biological context panel and image-credit overlay |

The images have a combined original download size below 1 MB. Exact URLs, authors, license links, retrieval timestamps, SHA-256 checksums, changes and intended roles are stored in bioforge_ui/static/media/credits.json. The same credits are accessible inside the app. Inclusion does not imply endorsement by the authors, Wikimedia or CDC.

All scientific figures remain programmatically generated from saved quantitative results. Context imagery is never substituted for measurements or validation figures.
