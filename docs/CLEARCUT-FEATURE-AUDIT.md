# Viedit — ClearCut Feature Implementation Audit

**Date:** 2026-12-20  
**Upstream:** https://github.com/SysAdminDoc/ClearCut  
**Source version inspected:** 3.82.0  
**Scope:** Static source inspection only. No APK was built and no device runtime test was performed.

## Why this audit matters

A feature name, UI entry, or engine class does not prove that the feature is operational. Each capability is classified by the implementation visible in source code, and must still pass integration and device tests before Viedit describes it as complete.

## Confirmed implementation evidence

| Capability | Source evidence | Current assessment |
|---|---|---|
| Text-based editing | `TextBasedEditEngine.computeCutRanges` maps selected transcript word indices to source-time cut ranges; filler-word detection handles unigrams and bigrams. | Editing logic exists; verify transcript UI and timeline command integration. |
| Smart reframe | `SmartReframeEngine` uses MediaPipe FaceDetector, verified model downloads, explicit consent gate, and video-frame analysis. | Face-based reframe implementation exists; test tracking quality, non-face subjects, and long clips. |
| Audio noise reduction | `NoiseReductionEngine` integrates DeepFilterNet and spectral-gate fallback, with explicit APPLIED/NO_OP/UNAVAILABLE/FAILED outcomes. | Real processing path exists; verify all ABI packaging and audio quality on target devices. |
| Inpainting / object removal | `InpaintingEngine` uses ONNX Runtime and a pinned LaMa model download with SHA-256 verification. | Image/video inpainting implementation is present in source; verify temporal consistency, user mask workflow, and export integration. |
| Speech transcription | Whisper engine and a model registry entry exist. The model registry records approximately 145.2 MiB for the Whisper tiny English assets. | Transcription path exists, but model footprint and supported languages need explicit verification. |

## Scaffolded / not operational from inspected source

| Capability | Source evidence | Assessment |
|---|---|---|
| AI frame interpolation | `FrameInterpolationEngine` explicitly logs that it is a stub; model-ready returns false, download returns false, and interpolation returns null. RIFE/NCNN/Vulkan is only a target integration plan. | Not implemented. |
| AI video upscaling | `UpscaleEngine` explicitly logs stub behavior; model-ready returns false, download returns false, and frame/video upscale return null. Real-ESRGAN is a target plan. | Not implemented. |
| True alpha-matte video background removal | `VideoMattingEngine` explicitly logs stub behavior; model-ready returns false, download returns false, and processing returns null. RVM is a target plan. | Not implemented. |

## Device and model constraints

- The inspected model registry lists Whisper tiny English assets at approximately 145.2 MiB total.
- LaMa inpainting model is approximately 174.3 MiB.
- DeepFilterNet model is approximately 7.6 MiB inside its Android AAR.
- Smart reframe's BlazeFace model is approximately 224 KiB.
- The RIFE interpolation and RVM video-matting models are not integrated; their comments are implementation plans, not downloadable/working features.
- These are model/package sizes, not peak RAM requirements. Peak RAM and thermal behavior must be measured separately.
- The upstream source contains memory-trim policies for thumbnail, waveform, and proxy caches. This does not prove that every ML workload is safe on a 4 GB RAM phone.

## Viedit acceptance gates

1. Keep working upstream systems unless tests reveal a concrete defect.
2. Mark every AI feature as one of: implemented, partially implemented, scaffold only, or not present.
3. Require model license, exact source revision, SHA-256, model size, and redistribution terms before enabling a model.
4. Require cancellable, resumable, bounded-memory processing for long media jobs.
5. For the target 4 GB device, prefer sequential frame processing, low-resolution preview, small tiles, one inference worker, cache trimming, and final export at a separately selected quality.
6. Verify the complete user path: UI action → engine → model/backend → timeline result → export.
7. Do not market stubbed engines as available features.

## Next inspection

Audit the UI-to-engine wiring and the project/timeline data model. In particular, determine whether the existing inpainting and text-edit engines are reachable from the editor UI, and identify all model downloads triggered automatically versus only after user consent.
