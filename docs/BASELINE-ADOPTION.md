# Viedit — ClearCut Adoption Baseline

**Status:** Adoption approved; source audit in progress.  
**Upstream:** https://github.com/SysAdminDoc/ClearCut  
**Audited branch:** `master`  
**Audited application version:** `3.82.0`  
**Audited source tree:** 1,282 paths (recursive Git tree; not a build verification).

## Decision

Viedit will be an Android-first native application using Kotlin and Jetpack Compose. ClearCut is the selected starting codebase so that Viedit can reuse an existing editor architecture instead of rebuilding the editing engine from scratch.

## Initial findings

- ClearCut is an Android application using Kotlin, Jetpack Compose, and Gradle.
- Its declared minimum Android SDK is 26 (Android 8.0); the target device's Android 13 meets that declared minimum.
- The build includes AndroidX Media3, FFmpegKitNext, ONNX Runtime, MediaPipe Tasks Vision, and DeepFilterNet-related dependencies.
- The upstream repository is MIT-licensed. This does **not** make every bundled dependency MIT-licensed; third-party notices and component-specific license obligations must be retained and reviewed.
- The upstream repository is read-only to the connected GitHub account. Viedit's repository is writable and currently empty.

## Required Viedit-specific changes

1. Replace upstream product branding, package identity, and application metadata with Viedit identity.
2. Establish a new Viedit release-signing identity. Do not reuse or attempt to reproduce the upstream developer's private signing key or certificate.
3. Review all third-party licenses, notices, source-offer obligations, and native binary provenance before distributing builds.
4. Inspect model download behavior, model sizes, offline behavior, and first-run storage requirements.
5. Profile preview, timeline interaction, decoding, export, and AI workloads on low-memory Android devices before enabling expensive features by default.
6. Preserve upstream attribution and MIT license text in redistributed source and binary releases.

## Important constraints

- The declared minimum SDK is not proof that every feature performs acceptably on every Android 13 device.
- A per-ABI APK size is not a measure of runtime RAM use.
- AI features may require separately downloaded model files and can have substantial CPU, memory, storage, and thermal costs.
- No successful Viedit build or device test has been performed yet.
- No upstream source files have been copied into this repository yet.

## Next audit tasks

- Map the source modules and editor subsystems (project model, timeline, preview, effects, audio, export, AI, persistence, and UI).
- Trace the native FFmpeg build, ABI packaging, and corresponding-source distribution requirements.
- Identify model files, download URLs, checksums, licenses, and memory requirements.
- Establish a clean Viedit application ID and signing configuration.
- Prepare a reproducible baseline build before changing editor behavior.
