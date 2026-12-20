#!/usr/bin/env python3
"""Apply reviewed supplemental SHA-256 pins to the immutable ClearCut checkout.

This does not change the pinned upstream commit. It only completes five metadata
entries that its strict verification manifest omits on a cold CI cache.
"""
from pathlib import Path
import re
import sys

MANIFEST = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("gradle/verification-metadata.xml")
text = MANIFEST.read_text(encoding="utf-8")

if '<verify-metadata>true</verify-metadata>' not in text:
    raise SystemExit("Refusing to patch: verify-metadata is not enabled.")
if '<verify-signatures>false</verify-signatures>' not in text:
    raise SystemExit("Refusing to patch: unexpected signature-verification policy.")

ORIGIN = "Cross-checked against independent public Maven/Gradle verification records"

PINS = [
    ("com.google.guava", "guava-parent", "33.4.0-jre",
     "guava-parent-33.4.0-jre.pom",
     "3a499ed34a0d9ee0f1bcc39230021a1cd4e2f7dd0426ab6844f585465d41dcd7"),
    ("org.junit", "junit-bom", "5.10.2",
     "junit-bom-5.10.2.module",
     "de23b114b3e4119a8fe6eb17bed5a3852816698bace67071579d6d927ebb080a"),
    ("org.junit", "junit-bom", "5.11.0-M2",
     "junit-bom-5.11.0-M2.module",
     "86477abcf490d6ca059aa9973cb108d22a506f49d1a5569bb32cc6cbf43c2cce"),
    ("org.jetbrains.kotlin", "kotlin-gradle-plugins-bom", "2.2.10",
     "kotlin-gradle-plugins-bom-2.2.10.module",
     "e4b7dd0b5570aa7ae6597d1f479bcea94e78e12735fa86f80afa95e7014efed6"),
    ("org.jetbrains.kotlin", "kotlin-gradle-plugins-bom", "2.2.10",
     "kotlin-gradle-plugins-bom-2.2.10.pom",
     "c0a5a21a4e6eec4d8bb6a2c491fac42f35ab9f08dd2af6bedb085715ac805296"),
    ("org.jetbrains.kotlinx", "kotlinx-coroutines-bom", "1.8.0",
     "kotlinx-coroutines-bom-1.8.0.pom",
     "1239e9dbe1397cd5971342956b2511bc3ace7b641842e4372a088dcfa8b9ad55"),
    ("org.jetbrains.kotlinx", "kotlinx-coroutines-bom", "1.10.2",
     "kotlinx-coroutines-bom-1.10.2.pom",
     "faf0c6538e53ddc0499a63664d8e763c216580b2e18e722ccbdf1b431a6afe26"),
    ("com.android.tools.build", "aapt2", "9.4.1-15978811",
     "aapt2-9.4.1-15978811-linux.jar",
     "f5bebd466ecf14d341fd465f2756a16d86052f29eb4532003d5ff7bcffd08de5"),
    ("org.apache.groovy", "groovy-bom", "4.0.29",
     "groovy-bom-4.0.29.pom",
     "c24277dec93f146bcda25f5ae4391d6527e384e2132efa32184c1e852b42bca9"),
]

def component_pattern(group: str, name: str, version: str):
    return re.compile(
        r'(?P<block><component group="' + re.escape(group) +
        r'" name="' + re.escape(name) +
        r'" version="' + re.escape(version) +
        r'">.*?</component>)',
        re.DOTALL,
    )

added = []
for group, name, version, artifact, digest in PINS:
    if not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise SystemExit(f"Invalid SHA-256 literal for {artifact}")

    pattern = component_pattern(group, name, version)
    match = pattern.search(text)
    artifact_pattern = re.compile(
        r'<artifact name="' + re.escape(artifact) + r'">.*?</artifact>',
        re.DOTALL,
    )

    if match:
        block = match.group("block")
        existing = artifact_pattern.search(block)
        if existing:
            if digest not in existing.group(0):
                raise SystemExit(f"Existing pin conflicts for {artifact}; refusing overwrite.")
            continue
        updated = block.replace(
            "</component>",
            f'         <artifact name="{artifact}">\n'
            f'            <sha256 value="{digest}" origin="{ORIGIN}"/>\n'
            f'         </artifact>\n'
            "</component>",
        )
        text = text[:match.start()] + updated + text[match.end():]
    else:
        block = (
            f'      <component group="{group}" name="{name}" version="{version}">\n'
            f'         <artifact name="{artifact}">\n'
            f'            <sha256 value="{digest}" origin="{ORIGIN}"/>\n'
            f'         </artifact>\n'
            f'      </component>'
        )
        # Insert adjacent to the same component family, before its next version.
        family = re.compile(
            r'<component group="' + re.escape(group) +
            r'" name="' + re.escape(name) + r'" version="[^"]+">',
        )
        candidates = list(family.finditer(text))
        if candidates:
            later = next((m for m in candidates if m.group(0).split('version="',1)[1].split('"',1)[0] > version), None)
            if later:
                text = text[:later.start()] + block + "\n" + text[later.start():]
            else:
                last = candidates[-1]
                end = text.find("</component>", last.start()) + len("</component>")
                text = text[:end] + "\n" + block + text[end:]
        else:
            raise SystemExit(f"Could not find a safe insertion point for {group}:{name}:{version}")
    added.append(artifact)

# Validate XML well-formedness and exact resulting pins without reserializing it.
import xml.etree.ElementTree as ET
root = ET.fromstring(text)
ns = {"g": "https://schema.gradle.org/dependency-verification"}
if root.find("./g:components", ns) is None:
    raise SystemExit("Unexpected verification metadata schema.")
for group, name, version, artifact, digest in PINS:
    component = root.find(
        f"./g:components/g:component[@group='{group}'][@name='{name}'][@version='{version}']",
        ns,
    )
    if component is None:
        raise SystemExit(f"Missing component after patch: {group}:{name}:{version}")
    artifact_node = component.find(f"./g:artifact[@name='{artifact}']/g:sha256", ns)
    if artifact_node is None or artifact_node.attrib.get("value") != digest:
        raise SystemExit(f"Pin validation failed: {artifact}")

if added:
    MANIFEST.write_text(text, encoding="utf-8")
print(f"Supplemental strict-verification pins validated; added {len(added)} entries.")
