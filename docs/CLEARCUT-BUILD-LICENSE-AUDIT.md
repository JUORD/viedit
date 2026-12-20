# Viedit — ClearCut Build Reproducibility & Dependency/License Audit

**Date:** 2026-12-20  
**Upstream:** https://github.com/SysAdminDoc/ClearCut  
**Default branch:** `master`  
**Scope:** Gradle/AGP/JDK/SDK configuration, native artifact pinning, dependency freshness evidence, CI discoverability, package identity/signing, and redistribution notices. Static repository inspection only. No clean checkout build or APK was executed.

## Executive decision

**Do not import/build ClearCut as Viedit's application unchanged yet.** The project has several unusually good supply-chain controls (Gradle distribution checksum, FFmpeg AAR checksum, generated dependency notices, native lockfile, and release verification scripts). However, the inspected dependency/security evidence is dated and has passed its own review horizon, and this audit could not verify a checked-in CI workflow or Gradle dependency-verification metadata file.

Use the source as a candidate baseline, but first refresh the evidence and prove a clean build from the exact upstream commit. Keep the original application identity and signing configuration out of Viedit.

## 1. Build toolchain

| Item | Upstream setting | Assessment |
|---|---|---|
| Gradle wrapper | 9.8.0 | Version pinned; distribution SHA-256 is configured |
| Android Gradle Plugin | 9.4.1 | Pinned in version catalog |
| Kotlin | 2.4.10 | Pinned; snapshot says newer stable candidate 2.4.20 is held pending probe |
| KSP | 2.3.11 | Pinned; snapshot records 2.3.12 as held pending probe |
| Compose BOM | 2026.08.00 | Pinned; snapshot records 2026.09.00 as held pending probe |
| Media3 | 1.11.1 | Pinned |
| Java source/target | 17 | Required toolchain |
| compileSdk / targetSdk | 37 / 37 | Requires Android SDK platform 37 |
| minSdk | 26 | Android 8.0+ |
| Modules | `:app`, `:baselineprofile` | Two Gradle modules |
| Gradle heap | `-Xmx8192m` default | Heavy for constrained machines; upstream probe commands override heap/workers |

### Device-build implication

The default Gradle heap requests 8 GiB before accounting for Android Studio/OS/daemon overhead. This is not a realistic local build target for a 4 GB RAM phone. Viedit development should use a remote build runner (for example, a verified GitHub Actions workflow) and distribute ABI-specific APKs; the phone should be used for installation and runtime testing, not compiling the project.

The upstream snapshot records passing local compatibility probes for some pins, but those are historical claims in repository data, not a build executed during this audit.

## 2. Build reproducibility and CI

### Controls found

- Gradle wrapper distribution URL is pinned to Gradle 9.8.0 with a SHA-256 checksum.
- The vendored FFmpegKitNext AAR is pinned by expected size and SHA-256 in both Gradle configuration and `native-lock.json`.
- FFmpegKitNext source commit, FFmpeg revision, build recipe, NDK version, enabled components, disabled components, and native component license identifiers are recorded.
- `scripts/verify_release_artifacts.py` validates APK metadata, ABI splits, release identity, checksums, signing fingerprints, package identity, public claims, distribution readiness, and 16 KB native alignment.
- The build script has a dedicated FFmpeg AAR checksum task.
- The project documents test, lint, QA assembly, and strict dependency verification probe commands.

### Not established in this audit

- No `.github` directory or upstream CI workflow was present at the inspected upstream commit. A test fixture names `.github/workflows/ci.yml` as an approved automation path, but that workflow file is not in the repository tree.
- **Correction to the first pass:** `gradle/verification-metadata.xml` is present (781,626 bytes; blob SHA `d4ae2a1c8049d561cd8db4944e20c116a965738c`). The earlier search missed it. The new remote workflow explicitly runs Gradle with `--dependency-verification strict`.
- Upstream `master` was pinned to commit `b9e6430daba1fb781dc7bb9a1c532a78b63228dd` (2026-11-19). The commit is unsigned according to GitHub's commit verification metadata; pinning makes the input immutable but does not establish a verified author signature.
- No clean-room build, dependency resolution, unit tests, lint, instrumentation tests, or APK signing verification has been run yet.

**Viedit action created:** `.github/workflows/clearcut-baseline.yml` checks out the exact upstream commit, installs Java 17 and Android SDK 37, checks for the wrapper/native artifacts, runs `:app:testQaUnitTest`, `:app:lintQa`, and `:app:assembleQa` with strict dependency verification, then uploads APKs and reports as a short-lived Actions artifact. It uses no release secrets and does not modify or copy upstream source into Viedit. The workflow is manual (`workflow_dispatch`) so the baseline build starts only when explicitly run from GitHub Actions.

## 3. Stale dependency and security evidence

Two important review dates are already past as of this audit:

1. `scripts/dependency_freshness_snapshot.json` says its evidence was reviewed on **2026-10-05**. Its own policy sets a **30-day review horizon** and says stale evidence must fail. That snapshot is therefore stale on 2026-12-20. It also records several newer candidate versions as held pending compatibility probes.
2. `third_party/ffmpeg-kit-next/native-lock.json` sets the FFmpeg source/security review deadline to **2026-10-31**. That date has passed. The pinned artifact and hash are useful provenance, but they do not establish that its security review remains current.

Before adopting the native stack:
- Refresh dependency freshness evidence using the repository's own refresh/probe scripts.
- Re-run strict dependency verification, QA unit tests, lint, and QA assemble.
- Re-review the FFmpeg advisory inventory, disabled codec/demuxer list, patch, and source recipe.
- Re-check every native AAR for 16 KB page alignment and package contents.
- Update the model registry and verify model hashes, provenance, and licenses.

## 4. Licensing and redistribution

### Top-level application

The upstream repository's `LICENSE` is MIT. A Viedit fork must retain the applicable upstream copyright and permission notice for copied substantial portions and clearly identify Viedit's modifications.

### Important bundled components

- **FFmpegKitNext / FFmpeg:** the pinned build is identified as LGPL-3.0-or-later. The upstream `NOTICE` and source-offer resources require corresponding-source access and preservation of license/source-offer materials. This is a release obligation, not optional attribution.
- **DeepFilterNet Android AAR:** identified as Apache-2.0; upstream DeepFilterNet code/weights are described as MIT or Apache-2.0. Preserve the relevant notices.
- **ONNX Runtime:** identified as MIT.
- **MediaPipe:** identified as Apache-2.0.
- **LaMa model:** the model registry says the original implementation is Apache-2.0 but also records Qualcomm Hugging Face metadata as `other` and explicitly asks reviewers to inspect NOTICE before release. Treat this model's redistribution terms as **not cleared** until the exact exported model artifact's license is confirmed.

### Notice-generation system

The Gradle build generates runtime open-source notices from the resolved release runtime graph and native lock data. Unknown dependency groups without a license mapping fail generation, and curated notice entries are checked against resolved dependencies. Preserve this mechanism or replace it with an equally strict, verified inventory; do not replace it with a hand-written short list.

## 5. Application identity and signing

- Upstream namespace and application ID are both `com.novacut.editor`.
- Upstream release signing is deliberately bound to its configured release identity and refuses a debug-key fallback.
- QA and streaming variants use application ID suffixes.

For Viedit:
1. Set a new namespace and application ID under Viedit's own reverse-domain identity before building distributable packages.
2. Remove any upstream release signing identity and create a Viedit-owned signing plan.
3. Never commit keystore files or passwords.
4. Keep debug/QA builds separately installable from any eventual release build.
5. Preserve upstream MIT/LGPL/third-party notices independently of the new product identity.

## 6. Decision matrix

| Area | Result | Required action |
|---|---|---|
| Gradle wrapper integrity | **Pinned** | Verify hash on clean runner |
| AGP/Kotlin/SDK toolchain | **Configured, not rebuilt here** | Re-run clean build |
| Default local build footprint | **Too large for 4 GB phone** | Use remote build runner; cap workers/heap |
| Dependency freshness | **Stale evidence** | Refresh and rerun probes |
| FFmpeg provenance | **Strongly pinned** | Refresh expired security review |
| Runtime license inventory | **Automated design present** | Preserve and validate all resolved artifacts |
| LaMa model redistribution | **Uncleared** | Verify exact artifact license/NOTICE |
| CI workflow | **Not verified** | Establish a working pipeline |
| Dependency verification metadata | **Not verified** | Confirm strict metadata in clean checkout |
| Viedit package identity | **Must change** | New namespace, app ID, signing identity |

## Recommendation

The source is technically promising, but it is not yet a verified Viedit baseline. The next safe action is a build-readiness branch or isolated remote build of the pinned upstream revision, with no branding or source modifications. Only after a clean build and refreshed legal/security evidence should we create the Viedit fork/import plan. Keep the original upstream MIT license and every applicable third-party license/source offer in the redistributed product.
