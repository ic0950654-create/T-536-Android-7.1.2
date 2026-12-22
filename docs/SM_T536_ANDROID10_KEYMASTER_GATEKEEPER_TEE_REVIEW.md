# SM-T536 Android 10 Keymaster / Gatekeeper / TEE compatibility review

Date: 2026-12-22
Target: SM-T536 / matisse10wifikx / Exynos 7870 / exact KOO AVG5 baseline
Scope: static architecture and evidence-boundary review only. No secret material or secure-world payloads accessed.

## Android 10 architecture boundary

Android 10 introduced Keymaster HAL 4.1. The Keymaster HAL is the normal-world interface to cryptographic operations; it does not itself provide a secure execution environment. A hardware-backed implementation requires a compatible trusted application in a TEE, a matching communication path, secure persistent state, and any required provisioning. Gatekeeper performs lock-screen credential enrollment and verification with retry throttling; the security-critical operation must remain in the isolated environment.

A HIDL service declaration, a library filename, or a dependency name is not proof that the secure-world side is present or compatible. Android 10's Keymaster version is not interchangeable with Android 12+ KeyMint.

## Exact AVG5 evidence boundary

The existing AVG5 audit records Trustonic/MobiCore-related candidates in the quarantined security inventory. The retained evidence does not establish:
- the exact TEE OS and version running on this board revision;
- exact Keymaster and Gatekeeper normal-world module API versions;
- matching Keymaster/Gatekeeper trusted applications and ABI/protocol compatibility;
- secure monitor / kernel driver / IPC device-node and permission closure;
- RPMB availability, key provisioning, secure-storage TA pairing or rollback state;
- key attestation provisioning or hardware security level;
- Android 10 compatibility of the legacy AVG5 security stack.

No inference of Keymaster 4.1, Gatekeeper 1.0, StrongBox, hardware-backed attestation, or a particular security level is justified by the current inventory.

## Safety and implementation decision

Keep all Trustonic/MobiCore, trustlet, secure-storage and provisioning candidates quarantined. Never publish or copy keys, keyboxes, attestation credentials, RPMB keys, trustlet payloads or secure-storage contents. Do not regenerate secrets, wipe RPMB, or replace a hardware-backed service with a stub/software implementation while representing it as secure.

Do not add a Keymaster/Gatekeeper service, VINTF entry, init rc, SELinux rule or product package until the complete normal-world/TEE/provisioning chain is independently proven. The Android 10 CDD's secure-lock-screen clauses and any legacy-launch exemption must be evaluated against the exact feature declarations before making a compliance claim.

## Result

Static architecture review completed. Exact target TEE/TA pairing, HAL API versions, RPMB provisioning and runtime behavior remain unverified and are hard blockers for secure credential and hardware-backed Keystore functionality. No device was operated, no secure material was accessed, and no ROM/service configuration was activated.

## References

- AOSP Hardware-backed Keystore: https://source.android.com/docs/security/features/keystore
- AOSP Gatekeeper: https://source.android.com/docs/security/features/authentication/gatekeeper
- Android 10 CDD: https://aosp.org.cn/static/docs/compatibility/10/android-10-cdd.pdf
