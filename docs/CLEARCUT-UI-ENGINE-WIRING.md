# Viedit — ClearCut UI-to-Engine Wiring Audit

**Date:** 2026-12-20  
**Upstream:** https://github.com/SysAdminDoc/ClearCut  
**Scope:** Static inspection of editor delegates, ViewModel routes, Compose panels, and capability registry. No build/device execution was performed.

## Findings

| Capability | UI / ViewModel route | Engine route | Status |
|---|---|---|---|
| Text-based editing | `V369FeaturesPanel`, `TranscriptEditorPanel`, `EditorClipAdjustmentPanelHost` | `V369Delegate.applyDeletions` → `TextBasedEditEngine.computeCutRanges` → clip splitting, ripple, timeline rebuild, save | **Wired**. Requires a transcript and selected clip/words. |
| Smart reframe | AI tool dispatch and an `EditorViewModel` action | `SmartReframeEngine.analyzeForReframe` with MediaPipe face detector | **Wired, model-gated**. Face tracking is not generic all-object tracking. |
| Object removal | AI tool dispatch in `AiToolsDelegate`; requires selected mask and model readiness | `InpaintingEngine.inpaintFrame` / `inpaintVideo`; output is applied back to the clip workflow | **Wired, model-gated**. LaMa model download is about 174.3 MiB. |
| Background removal | AI tool dispatch via `runRemoveBg` | MediaPipe segmentation result selects a clip-level `BG_REMOVAL` effect; chroma-key fallback exists | **Wired with limitations**. The inspected route uses a segmentation analysis and a render effect; it is not evidence of a full RVM alpha-matte pipeline. |
| Auto captions | AI tool dispatch via `runAutoCaptions` | Whisper when ready; otherwise timing/energy fallback | **Wired, model-gated**. Without transcription, the fallback creates timing markers, not word-accurate transcript text. |
| Audio noise reduction | A separate ViewModel workflow calls `noiseReductionEngine.analyzeNoise` and selects a processing mode | `NoiseReductionEngine` includes DeepFilterNet and spectral-gate processing with typed outcomes | **Engine wired in a separate workflow**. Important caveat: the `AiToolsDelegate.runDenoise` quick-tool route inspected here only applies volume boost and minimum fades after analysis; it does not call `NoiseReductionEngine.processAudio`. Do not assume every button labelled denoise reaches the real DSP path. |
| Video upscaling | AI tool dispatch exists | `UpscaleEngine` returns stub results | **Not operational**. Preflight correctly marks dependency missing. |
| Frame interpolation | AI tool dispatch exists | `FrameInterpolationEngine` returns stub results | **Not operational**. Preflight correctly marks dependency missing. |
| RVM background matting | AI tool dispatch exists | `VideoMattingEngine` returns stub results | **Not operational**. Preflight correctly marks dependency missing. |

## Architecture observations

- ClearCut uses delegate classes to keep the editor ViewModel manageable. AI actions are dispatched through `AiToolsDelegate`; text editing is handled by `V369Delegate`.
- Model readiness and download prompts are centralized through `AiToolRequirements` and `AiModelRequirementSheet`. This is a useful pattern for Viedit's model manager.
- The UI-to-engine wiring is not uniform: some capabilities use explicit engine calls, some apply editor effects after analysis, and some expose a UI action whose engine is still a stub.
- The capability registry is useful but should be cross-checked against actual call paths. The quick denoise route illustrates why a registry entry alone is not enough.

## Viedit decisions

1. Preserve the delegate architecture where it reduces coupling, but rename and reorganize packages under Viedit's application identity.
2. Keep a single capability registry with four states: `working`, `working_with_limits`, `model_required`, and `not_implemented`.
3. Make the selected processing backend visible in the UI. A quick analysis must not be presented as completed noise removal.
4. For background removal, keep the existing MediaPipe effect route as a lightweight first version; treat RVM as a separate future quality upgrade only after model and license verification.
5. Preserve model download prompts, explicit consent gates, checksum verification, and user cancellation.
6. Add end-to-end tests for every advertised AI action: UI trigger → requirement gate → engine → project/timeline mutation → export.

## Next inspection

Review project/timeline persistence and rendering integration for generated effects, masks, keyframes, and inpainting outputs. Then prepare the upstream fork/import plan and a minimal reproducible Android build before changing product branding.
