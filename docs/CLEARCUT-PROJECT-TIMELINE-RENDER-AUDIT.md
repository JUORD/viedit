# Viedit — ClearCut Project, Timeline & Render Integration Audit

**Date:** 2026-12-20  
**Upstream inspected:** https://github.com/SysAdminDoc/ClearCut  
**Scope:** Canonical project document, Room/autosave persistence, recovery safety, timeline composition, effect rendering, and object-removal output handoff. Static source inspection only; no Gradle build, emulator run, or device export was performed.

## Executive result

ClearCut has a comparatively mature project boundary and recovery design. Its editor state is serialized through a versioned project document, saved through a coordinator to Room and an autosave file, and rendered through a shared composition-planning layer. This is a strong base for Viedit.

The main risks for adoption are not the existence of the timeline itself, but verifying every model field and media asset survives a full edit → save → close → reopen → preview → export cycle, and ensuring expensive AI-generated replacement media is registered and cleaned up safely.

## 1. Project document and persistence

### Verified architecture

- `ProjectDocument` combines project metadata and `AutoSaveState`; it enforces matching project/state IDs and a supported document version.
- `ProjectDocumentApplicator` is the canonical encode/decode boundary. New writes use a versioned envelope; legacy root-level autosave JSON is migrated.
- The document stores project identity/name, aspect ratio, frame rate numerator/denominator, resolution, timestamps, duration, thumbnail, template, proxy setting, version, notes, and edit state.
- `ProjectPersistenceCoordinator` writes the Room project and media-asset rows, then writes the autosave document. Its result distinguishes database success from autosave success.
- `EditorDocumentCoordinator` serializes save operations with a mutex and coordinates project open, recovery, backup recovery, and autosave lifecycle.
- Autosave uses a fingerprint to avoid rewriting unchanged documents, writes a temporary file, syncs it, rotates the previous primary to a backup, then atomically replaces the primary.
- Recovery reads do not mutate recovery artifacts. Corrupt, future-schema, and partially restored projects are distinguished. A partial restore is explicitly dangerous to autosave because it could overwrite the richer original with truncated state.
- The persistence coordinator has tests for ordered writes, blocked persistence, and autosave failure. The document codec has round-trip, legacy migration, unknown-field, partial-restore, future-schema, and re-key tests.

### Adoption status

<badge color="success">Strong foundation</badge> Versioned project envelope, migration path, recovery backup, and tested save boundary are present.

### Viedit requirements

1. Preserve the canonical document boundary; do not let UI panels write Room or autosave files independently.
2. Keep schema migration and partial-restore warnings visible. Never autosave a partial restore until the user explicitly chooses to commit it.
3. Add a Viedit-specific schema version and migration tests before changing model fields.
4. Verify that every timeline domain we intend to support is included in the serialized state and round-trips losslessly: clips, compound clips, effects, audio effects, masks and mask keyframes, clip keyframes, captions/transcripts, overlays, transitions, drawings, tracked objects, markers, media assets, and proxy references.
5. Treat database success and recovery-file success as separate outcomes in the UI.

## 2. Timeline composition and rendering

### Verified architecture

- `PreviewCompositionPlan` is a pure selection contract built from `CompositionPlanBuilder`; it separates visual tracks, audio tracks, solo-track policy, and project duration.
- `CompositionPlanBuilder` is also used by export planning in `VideoEngine`, reducing the risk that preview and export interpret track visibility/order differently.
- `EffectBuilder` maps editor effect models to Media3 effects and validates/clamps numeric parameters before constructing shader effects.
- `VideoEngine` applies shared transform/opacity handling, including keyframe-animated properties, while building rendered clip effects.
- Tests exist for composition boundary rules and preview track selection/audio mute-solo-volume policy.

### Adoption status

<badge color="success">Shared render architecture</badge> The source contains common composition planning and a central effect-to-render mapping.

### Remaining verification

Static inspection does not prove pixel-identical preview and export. Viedit must run render fixtures covering:
- overlapping visual tracks and track ordering;
- hidden, muted, solo, and audio-only tracks;
- transforms, opacity, masks, blend modes, and keyframes;
- speed curves, reverse, transitions, and compound clips;
- text/image overlays and caption burn-in;
- HDR/color policy and unsupported-effect degradation;
- export cancellation, resume, and interrupted output cleanup.

Unsupported effects must be rejected or clearly disclosed; they must not silently render as no-ops.

## 3. AI-generated media and project handoff

### Object removal path

The inspected UI route:
1. Requires a selected editor mask and a ready/downloaded LaMa model.
2. Processes a video by rendering the mask at each decoded frame, or processes a still image as a single frame.
3. Writes the generated result into the app's managed-media directory.
4. Replaces the clip's `sourceUri` with the generated output, clears the proxy URI, removes the now-baked mask, rebuilds the player timeline, and saves the project.

The video path processes frames sequentially and stores temporary PNG frames before FFmpeg re-encodes the output with source audio. This avoids allocating a full video's masks in memory, but still creates significant temporary disk I/O and CPU/RAM pressure.

### Risks to resolve before Viedit adopts it

- The generated output is assigned as a new clip source. Verify the output is registered in the canonical media-asset manifest/Room rows and retained by managed-media garbage collection after restart.
- Verify undo/redo restores the old source and mask correctly, and that the generated file is not deleted while an undo checkpoint still references it.
- Verify failed/cancelled processing deletes partial outputs and temporary frames without deleting a previous valid result.
- Verify video frame sampling preserves the original frame rate, duration, rotation metadata, audio sync, and variable-frame-rate timing. The inspected implementation derives a nominal FPS and encodes an image sequence; VFR fidelity needs explicit testing.
- On low-memory devices, impose duration/resolution limits, cancellable chunk processing, storage preflight, and clear progress/space estimates. The ~174 MiB LaMa model size is not its peak RAM requirement.

### Adoption status

<badge color="warning">Connected, lifecycle needs validation</badge> The object-removal route updates the clip and saves the project, but managed-media registration, undo retention, cancellation cleanup, and timing fidelity need end-to-end proof.

## 4. Overall adoption decision

| Area | Assessment | Viedit action |
|---|---|---|
| Project document | Ready as architectural reference | Preserve versioned envelope and migration tests |
| Room + autosave | Ready as architectural reference | Keep one write coordinator and backup recovery |
| Partial recovery safety | Strong design | Preserve explicit commit gate |
| Timeline composition | Ready as architectural reference | Retain shared composition planner |
| Effect rendering | Broad implementation present | Build preview/export regression fixtures |
| Object-removal media handoff | Integrated, not fully validated | Test media manifest, undo, GC, cancellation |
| Low-memory operation | Not proven on target phone | Profile on 4 GB RAM device before enabling heavy AI defaults |

## Recommendation

Proceed to a reproducible upstream build and dependency/license review only after recording these integration risks. Do not copy the project wholesale yet. First establish a baseline build from the exact upstream revision, then import the persistence, timeline, and render subsystems as a coherent unit with their tests. Avoid cherry-picking isolated engines without their document, media, and export contracts.
