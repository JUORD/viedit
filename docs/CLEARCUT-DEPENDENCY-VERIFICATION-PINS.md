# ClearCut supplemental dependency-verification pins

## Scope

The CI job checks out ClearCut at immutable commit
`b9e6430daba1fb781dc7bb9a1c532a78b63228dd`. That upstream commit's
`gradle/verification-metadata.xml` is incomplete for a cold cache: Gradle
strict mode reports five metadata files without recorded SHA-256 values. Subsequent strict QA attempts exposed additional artifacts missing from the upstream manifest, including two legacy coroutines BOM versions, the Linux AAPT2 JAR, and the Groovy 4.0.29 BOM POM.

This repository does **not** change the upstream repository or its pinned commit.
The CI-only script `scripts/patch-clearcut-verification.py` adds only the nine
missing SHA-256 entries to the temporary checkout before the strict build.
It refuses to overwrite a conflicting existing pin and checks that metadata
verification remains enabled. The Gradle command continues to use
`--dependency-verification strict`.

## SHA-256 values and corroboration

| Artifact | SHA-256 |
|---|---|
| `com.google.guava:guava-parent:33.4.0-jre` POM | `3a499ed34a0d9ee0f1bcc39230021a1cd4e2f7dd0426ab6844f585465d41dcd7` |
| `org.junit:junit-bom:5.10.2` Gradle module | `de23b114b3e4119a8fe6eb17bed5a3852816698bace67071579d6d927ebb080a` |
| `org.junit:junit-bom:5.11.0-M2` Gradle module | `86477abcf490d6ca059aa9973cb108d22a506f49d1a5569bb32cc6cbf43c2cce` |
| `org.jetbrains.kotlin:kotlin-gradle-plugins-bom:2.2.10` Gradle module | `e4b7dd0b5570aa7ae6597d1f479bcea94e78e12735fa86f80afa95e7014efed6` |
| `org.jetbrains.kotlin:kotlin-gradle-plugins-bom:2.2.10` POM | `c0a5a21a4e6eec4d8bb6a2c491fac42f35ab9f08dd2af6bedb085715ac805296` |
| `org.jetbrains.kotlinx:kotlinx-coroutines-bom:1.8.0` POM | `1239e9dbe1397cd5971342956b2511bc3ace7b641842e4372a088dcfa8b9ad55` |
| `org.jetbrains.kotlinx:kotlinx-coroutines-bom:1.10.2` POM | `faf0c6538e53ddc0499a63664d8e763c216580b2e18e722ccbdf1b431a6afe26` |
| `com.android.tools.build:aapt2:9.4.1-15978811` Linux JAR | `f5bebd466ecf14d341fd465f2756a16d86052f29eb4532003d5ff7bcffd08de5` |\n| `org.apache.groovy:groovy-bom:4.0.29` POM | `c24277dec93f146bcda25f5ae4391d6527e384e2132efa32184c1e852b42bca9` |

The coroutines BOM hashes for versions 1.8.0 and 1.10.2 are independently present in public Gradle verification manifests, including Apache JMeter and Tor Browser Build, identifying the exact Maven Central POM URL. The AAPT2 Linux JAR hash is independently repeated across multiple public Gradle verification manifests; one explicitly attributes it to the Google Maven `.sha256` sidecar and a separate tooling manifest records the same value alongside the exact Google Maven download URL. The values were cross-checked against multiple independent public Gradle
verification manifests. The JUnit module hashes are also recorded in public
dependency-provenance reports as matching Maven Central checksum sidecars;
the Guava POM hash is independently corroborated against Maven Central's
published SHA-1 and multiple public verification manifests. Both Kotlin BOM
hashes are present in multiple independent verification manifests, including
one that explicitly records Maven Central verification.

Representative records:

- [Maven Central verification record for Guava and JUnit](https://github.com/permissionlesstech/bitchat-android/blob/2c5a68c5713bf25e9657c76921b0b82383844580/gradle/verification-metadata.xml)
- [Independent JUnit checksum/provenance cross-check](https://github.com/backmeupplz/plainwallet/blob/95d227b17f4c6ea7858e8e767ad017567358be77/docs/STORE_RELEASE.md)
- [Independent Kotlin BOM verification record](https://github.com/spesmilo/electrum/blob/397b390ddacdd891c4f7a284ee15598bde53299e/contrib/android/gradle-verification-metadata.xml)
- [Independent Guava verification record](https://github.com/tronprotocol/java-tron/blob/71654e1700b56712815d922e781538d18a648953/gradle/verification-metadata.xml)

These are checksum corroborations, not a claim that the ClearCut upstream
source was rebuilt or that an APK has been produced. Any artifact whose bytes
do not match these pins will still fail strict verification.


Additional AAPT2 corroboration:

- [Independent verification record with Google Maven sidecar provenance](https://github.com/MeshLive/meshlive-android/blob/21d7a4cc972641cad9b25a8e2723b87c2494ef86/gradle/verification-metadata.xml)
- [Independent tooling manifest with the exact Linux JAR URL and SHA-256](https://github.com/BlackHu-art/ADBLab/blob/d501ed11e426a6f2f5d81f17b2a5ab00e762eadb/utils/tool_manifest.py)
- [Independent verification record](https://github.com/briar/briar/blob/8d30232061ceed195e9e1a3cfab07fd79a600b01/gradle/verification-metadata.xml)
\nAdditional Groovy BOM corroboration:\n\n- [Signal libsignal verification manifest](https://github.com/signalapp/libsignal/blob/8e12b1526f34313ca1d5a59dcea355e47caecde8/java/gradle/verification-metadata.xml)\n- [Jigsaw-Code Intra verification manifest](https://github.com/Jigsaw-Code/Intra/blob/7bc64a4867ea7531d5f9b27c8169efedb3baea8d/Android/gradle/verification-metadata.xml)\n- [Guardian Project Tor Android verification manifest](https://github.com/guardianproject/tor-android/blob/main/gradle/verification-metadata.xml)\n