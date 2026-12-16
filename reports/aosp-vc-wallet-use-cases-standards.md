# Digital Wallet for the COVESA AOSP Platform: Use Cases and Open-Source Foundations

**Date:** 2026-08-12 (fact-checked and updated 2026-09-21 and 2026-12-16 — see Revision Notes at end)  
**Author:** Ted Guild (COVESA)  
**Intended audience:** COVESA AOSP App Framework Standardization Group  
**Related work:** [COVESA Vehicle Credentials Vocabulary](https://github.com/COVESA/vehicle-credentials-vocabulary) (Verifiable Vehicle Credentials, VVC), COVESA In-Car Wallet project, [W3C VC v2.0](https://www.w3.org/TR/vc-data-model-2.0/), ISO 18013-5; see also [Related reports in this repository](#related-reports-in-this-repository)

---

## Purpose

DRAFT — regulatory and workflow details remain to be validated with the relevant authorities.

This document is a proposal input for the COVESA AOSP App Framework Standardization Group to consider whether to establish a **digital wallet workstream** within the COVESA AOSP SDK.

It makes the case that: (1) a significant and growing class of automotive use cases requires verifiable credential (VC) management on the head unit and cannot be served by the Google Automotive Services (GAS) stack alone; (2) several viable open-source wallet foundations exist that could be integrated into the COVESA SDK as a shared library; and (3) adjacent COVESA projects (In-Car Wallet, Vehicle Credentials Vocabulary) are already active and need a credential management layer to complete their work.

The document enumerates concrete use cases, analyzes open-source wallet candidates, and identifies the specific gap in the current AOSP App Framework scope that a new workstream would address.

---

## AOSP in the Automotive Context

### COVESA AOSP App Framework vs. AAOS

Two distinct automotive Android ecosystems are relevant here:

**Android Automotive OS (AAOS)** is Google's commercial automotive Android product. Vehicles shipping with Google Automotive Services (GAS) get the full Google stack — Google Maps, Google Play, Google Pay, and the Android Digital Credentials API (a Credential Manager API based on the [W3C Digital Credentials API](https://www.w3.org/TR/digital-credentials/)) via Google Play Services. GAS is a licensing agreement; the wallet and identity credential functionality it provides is not open source and not available without Google's involvement.

**COVESA AOSP App Framework Standardization Group** works on the complementary open-source layer: AOSP *without* GAS. Chaired by representatives from FORVIA, BMW, and GM, this group standardizes shared libraries (the COVESA SDK) that enable automotive apps to work across any AOSP-based head unit, regardless of manufacturer or GAS licensing status. Current workstreams are UnifiedPush Notifications, Entertainment, Emulator, Data, and the COVESA SDK itself (with an Automotive AOSP App Host under discussion). Digital wallet is not yet a COVESA AOSP workstream — it is a gap.

**COVESA In-Vehicle Payments** is a separate COVESA project focused on the payment and transaction layer. It is led by Mavi and Starfish; participants include GM, Infineon, Worldpay, Appsfactory, Endava, and (as additional or pending members) Verra Mobility, Pair Point, Sheeva.AI and the FIDO Alliance. Its primary focus is in-vehicle payments (toll, parking, EV charging, fuel), with some overlap into authentication via the FIDO Alliance connection. A white paper is in progress and a Plug & Charge demonstration was planned for the May 2025 AMM in Berlin.

**The gap:** Neither the COVESA AOSP group nor the In-Car Wallet project currently addresses W3C VC / ISO 18013-5 credential management as a distinct software layer on AOSP head units without GAS. That gap is where the use cases below live, and where an open-source wallet solution is needed.

### Why the GAS Dependency Matters

On a GAS device, the Android Credential Manager [Digital Credentials API](https://developer.android.com/identity/digital-credentials) handles presentation natively and routes OpenID4VP requests to installed wallet apps. Android's documentation names two credential formats, IETF SD-JWT VC and ISO mdoc; W3C VC Data Model credentials are not among them. On a non-GAS AOSP head unit, that Play Services-delivered API should be assumed absent (not verified for every AOSP build). A VC wallet must therefore either:

1. **Embed a complete wallet library** (credential storage, key management, presentation protocol) directly in a COVESA AOSP library or OEM app, or
2. **Leverage an open-source wallet** (see §Open-Source Wallet Options) that can run without Play Services.

Option 1 aligns with the COVESA AOSP SDK model. Option 2 requires selecting a wallet project with an appropriate architecture and license.

---

## Priority Use Cases for Initial Scope

Before the full enumeration below, this section identifies the three use cases that are most mature, have active standards support, and most clearly require head-unit credential holding. These are the recommended starting point for any COVESA AOSP wallet workstream MVP.

> **Strategic note (per Manu Sporny / Digital Bazaar, Aug 2026):** The fastest path to demonstrated viability is not to build a full head-unit wallet across all 20 use cases, but to (1) implement the **verifier** side on the head unit first — much simpler than full issuance — and (2) target the narrow set of credentials that genuinely cannot be held on the driver's phone. The driver's phone wallet (Apple Wallet, Google Wallet, or a W3C VC-compatible wallet) handles the majority of personal credential use cases today. The AOSP group work item should be scoped accordingly.

| Priority | Use Case | Why Head-Unit Holds (Not Phone) | Standards Ready |
|---|---|---|---|
| 1 | UC-1: mDL / vehicle registration presentation | Registration is vehicle-bound; phone is an acceptable relay but not the primary holder | ISO 18013-5, COVESA VVC — production |
| 2 | UC-5 / UC-6: Proof of Insurance + eFNOL | POI must be accessible when phone is absent/damaged; eFNOL is autonomously triggered by sensors | COVESA VVC ProofOfInsuranceCredential (released); `fnolEndpoint` and FNOL credential proposed (see FNOL report); OpenID4VCI 1.0 final |
| 3 | UC-10: Plug & Charge / EV fleet billing | ISO 15118-20 vehicle-to-charger authentication requires no phone; fleet billing binds to vehicle identity | ISO 15118-20 — required for new/renovated EU charging points from 1 Jan 2027 (Delegated Regulation (EU) 2025/656 under AFIR) |

Everything else in this document is **extended scope** — real use cases, but better addressed once the MVP verifier and core holder capabilities are proven.

---

## Standards Readiness

| Standard | Status (2026) |
|---|---|
| [W3C VC Data Model v2.0](https://www.w3.org/TR/vc-data-model-2.0/) | W3C Recommendation (15 May 2025), together with the rest of the VC 2.0 family below |
| [W3C Data Integrity 1.0](https://www.w3.org/TR/vc-data-integrity/), [EdDSA](https://www.w3.org/TR/vc-di-eddsa/) and [ECDSA](https://www.w3.org/TR/vc-di-ecdsa/) cryptosuites | W3C Recommendations (15 May 2025); due for a quick republication that moves their cryptographic algorithms to safer choices |
| [Securing VCs using JOSE and COSE](https://www.w3.org/TR/vc-jose-cose/) | W3C Recommendation (15 May 2025; republished 13 Oct 2026) |
| [W3C Bitstring Status List v1.0](https://www.w3.org/TR/vc-bitstring-status-list/), [Controlled Identifiers v1.0](https://www.w3.org/TR/cid-1.0/) | W3C Recommendations (15 May 2025) |
| W3C work in progress | [BBS cryptosuites](https://www.w3.org/TR/vc-di-bbs/) (CR Draft); [Recognized Entities](https://www.w3.org/TR/vc-recognized-entities-1.0/) (WD 9 Dec 2026, CR approved); [VC Barcodes](https://www.w3.org/TR/vc-barcodes-1.0/) (CA DMV prints them on licences since late 2025); [VC Forgery Defense](https://www.w3.org/TR/vc-forgery-defense-1.0/) (WD); [Quantum-Resistant Cryptosuites](https://www.w3.org/TR/vc-di-quantum-resistant-1.0/) (FPWD, experimental); [Render Method](https://www.w3.org/TR/vc-render-method/) and [Confidence Method](https://www.w3.org/TR/vc-confidence-method/) (WDs). See the [completeness analysis](w3c-verifiable-credentials-completeness-analysis.md#13-in-progress-stated-openly) |
| W3C VC API / [VCALM 1.0](https://www.w3.org/TR/vcalm-1.0/) | VC API: W3C CCG Community Report (active); HTTP API for issuer and verifier interactions; supported by CA DMV's OpenCred verifier. VCALM (VC WG, Working Draft) complements it with HTTP APIs for issue, verify and exchange; it is not described as a successor |
| [W3C Digital Credentials API](https://www.w3.org/TR/digital-credentials/) | Working Draft (Dec 2026), shipping in Chrome; Android exposes it through Credential Manager |
| SD-JWT | IETF RFC 9901 (Nov 2025); an IETF approach that competes with, rather than completes, W3C JOSE/COSE |
| SD-JWT VC | IETF Internet-Draft (draft-ietf-oauth-sd-jwt-vc-28, 30 Nov 2026), approved and in the RFC Editor queue as of Dec 2026 |
| ISO/IEC 18013-5:2021 (mDL) | Published (proximity only; second edition in draft); TSA lists 22 states plus Puerto Rico (Dec 2026; Utah's acceptance ends 1 Jan 2027) |
| ISO/IEC TS 18013-7:2025 | Technical Specification (2025 edition replaces 2024); adds Digital Credentials API binding (Annex C) |
| [OpenID4VP 1.0](https://openid.net/specs/openid-4-verifiable-presentations-1_0-final.html) | OpenID Foundation Final (July 2025); carries W3C VC, SD-JWT VC and mdoc |
| [OpenID4VCI 1.0](https://openid.net/specs/openid-4-verifiable-credential-issuance-1_0.html) | OpenID Foundation Final (16 Sept 2025) |
| Android Digital Credentials API | GA (April 2025); Play Services-based, so GAS devices only; documented formats are SD-JWT VC and mdoc |
| eIDAS 2.0 / EUDIW | Member states must provide at least one wallet by 24 December 2026 (Reg. (EU) 2024/1183 Art. 5a) |
| ISO 15118-20 | Delegated Regulation (EU) 2025/656 (amending AFIR Annex II): EN ISO 15118-20 communication required for recharging points newly installed or renovated from 1 Jan 2027 (public and private); ISO 15118-2 for public points from 8 Jan 2026 |
| [COVESA Vehicle Credentials Vocabulary](https://github.com/COVESA/vehicle-credentials-vocabulary) | Active (v1rc5, 19 Oct 2026; v1 staged); defines Registration, Title, VehicleInsurance and ProofOfInsurance credentials; contributed by the State of California; CA DMV Wallet already holds vehicle title and registration credentials |
| IEEE 1609.2 / 1609.2.1 | Published; IEEE 1609.2.1-2026 (July 2026) supersedes the 2022 edition; SCMS pseudonym certificate management for V2X |
| 3GPP NR-V2X (Release 16/17) | Published; PC5 sidelink unicast/groupcast/broadcast |
| ETSI ITS / EN 302 636 series | Published; European C-ITS message and security standards |
| SAE J2735 | Published; Basic Safety Message and V2X data dictionary |
| 5GAA SCMS Certificate Policy (TR) | Published July 2025 ("Credential Management Supporting V2X Commercial Deployments"); North American V2X credential policy |
| CCC Digital Key | Release 4.x current (DK 4.0 announced July 2025); BLE/UWB/NFC phone-as-key |

---

## Head Unit vs. Phone: Holder, Verifier, and Fast-Path Roles

Not every credential should live on the vehicle, and not every head-unit capability requires holding credentials at all. The right architecture depends on three roles — **Holder** (stores the credential and controls presentation), **Issuer** (signs and delivers), and **Verifier** (validates a presented credential) — and on three questions: (a) is the credential vehicle-bound or person-bound? (b) must it be available autonomously without the driver's phone? (c) is it triggered by vehicle sensor events rather than driver action?

### Fast Path: Phone-Holds / Head-Unit-Verifies

The fastest path to demonstrating VC viability in automotive is to implement the **verifier** role on the head unit first. This requires no new wallet infrastructure — only a credential verification library and a trust registry. The driver's phone wallet (Apple Wallet, Google Wallet, or any W3C VC / ISO 18013-5 compatible wallet) holds and presents credentials over BLE/NFC. The head unit verifies. This already works for mDL today.

Implementing the head unit as a verifier first covers: driver authentication at ignition (mDL from phone), access control (fleet driver assignment from phone), and law enforcement stop (officer's phone or MDT presents, vehicle head unit or officer verifier checks). No new OEM wallet software is required on the vehicle side beyond a verification library.

### When Head-Unit Holding Is Genuinely Required

Head-unit holding is justified only when:
- The credential is **vehicle-subject** (the vehicle, not the driver, is the named subject), or
- Presentation must happen **autonomously** (no human present or phone available), or
- The credential is **sensor-triggered** at a moment when human action is not possible

| Credential Type | Role on Head Unit | Phone Alternative? | Rationale |
|---|---|---|---|
| Vehicle registration / title | **Holder** | No | Vehicle-bound; must persist without driver's phone; needed if vehicle is unoccupied |
| Proof of Insurance (POI) | **Holder** | Fallback only | Required at accident scene when phone is damaged or absent; used by autonomous eFNOL |
| Incident / FNOL VC | **Issuer + Holder** | No | Generated by vehicle sensors at moment of impact; phone may be damaged |
| Theft alert VC | **Issuer + Holder** | No | Submitted autonomously when no occupant is present |
| Fleet / vehicle assignment | **Holder** | BLE relay acceptable | Controls vehicle access; must persist across driver changes |
| Fleet compliance bundle | **Holder** | No | USDOT, IFTA, inspection credentials are vehicle-specific |
| ELD / HOS driver identity | **Holder** | Workaround | Must bind to the vehicle's electronic log |
| Weigh station pre-clearance | **Holder** | No | Geofence-triggered, automated |
| UBI / telematics consent | **Holder** | No | Consent scope is tied to vehicle signals; must persist across driver changes |
| Cross-border cargo bundle | **Holder** | No | Cargo + vehicle credentials travel with the truck |
| ISO 15118 Plug & Charge (EV) | **Holder** | No | Vehicle-to-charger authentication; ISO 15118 protocol has no phone path |
| Mobile Driver's License (mDL) | **Verifier only** | Phone holds | Person-bound identity; head unit relays or verifies via CCC Digital Key BLE |
| Payment credentials (consumer) | **Verifier / relay** | Phone holds | Card network tokenization is phone-resident |
| EV charging — fleet billing | **Holder** | Workaround | Fleet cost allocation requires vehicle identity credential at the head unit |
| Toll payment — fleet | **Holder** | Workaround | Fleet account binding requires vehicle identity |

**Summary principle:** The AOSP group's fastest contribution is a **verifier library** that works without GAS — this covers mDL at ignition, access control, and law enforcement stops immediately with no new wallet infrastructure. Head-unit *holding* is justified for vehicle-subject, autonomously-triggered, and sensor-generated credentials: registration, POI, FNOL, fleet compliance, Plug & Charge. Personal identity (mDL) and consumer payment credentials are and should remain phone-resident; the head unit verifies or relays them.

---

## Open-Source Wallet Options for AOSP Head Units

Five open-source wallet projects are viable candidates for automotive deployment. None was designed for head units; all require adaptation. The table summarizes, with detailed assessments below. A companion survey of phone-oriented wallets is in [Open-source wallets for AOSP](aosp-open-source-wallets-comparison.md); the [W3C completeness analysis](w3c-verifiable-credentials-completeness-analysis.md#4-open-source-w3c-vc-implementations-a-vendor-can-leverage) lists the open-source libraries that implement the W3C VC Data Model. Two governance changes affect this list: the OpenWallet Foundation (OWF) is being absorbed into LF Decentralized Trust (LFDT) effective 1 January 2027 ([LFDT announcement, 1 Sept 2026](https://www.lfdecentralizedtrust.org/announcements/openwallet-foundation-to-move-to-lf-decentralized-trust); existing project governance and charters are stated to remain unchanged), and the Aries-lineage projects (ACA-Py, Credo, Bifold) now live in a separate `digital-credential-frameworks` GitHub organization described as the proposed shared LFDT home.

| Project | License | Language | Credential Formats | Protocols | GAS-Free? | Maturity | Automotive Fit |
|---|---|---|---|---|---|---|---|
| OWF Multipaz | Apache 2.0 | Kotlin Multiplatform | mdoc, SD-JWT VC (no W3C VC Data Model) | OpenID4VP, OpenID4VCI, 18013-5/7, Digital Credentials API | Yes | Pre-1.0 (0.103.0, 11 Dec 2026; README expects 1.0 around late 2026 or early 2027) | **Best fit** |
| EUDI Reference Wallet | Libraries Apache 2.0; UI app EUPL-1.2 | Kotlin (Android) | mdoc, SD-JWT VC (no W3C VC) | OpenID4VP, OpenID4VCI, 18013-5 | Partial | Reference implementation (basis for LSPs and national wallets; not itself production); wallet-core library v1.0.0 on 4 Dec 2026 | Good for EU scope |
| Procivis One | Apache 2.0 | Rust core + React Native | mdoc, SD-JWT VC, W3C VC (JSON-LD/JWT) | OID4VC, 18013-5 | Yes (core) | Production (Swiss public sector) | Moderate fit |
| OWF Bifold | Apache 2.0 | React Native | W3C VC, AnonCreds, SD-JWT VC, mdoc (via Credo) | DIDComm, OID4VC | Yes | Production; removed from OWF active roster June 2026; repository now under `digital-credential-frameworks` | Low fit (phone-first) |
| SpruceID SpruceKit Mobile | Apache 2.0 (Rust crates MIT/Apache 2.0) | Kotlin/Swift over Rust | W3C VC, DID, 18013-5, SD-JWT | OpenID4VP, 18013-5 | Yes | Pre-1.0, unaudited (0.19.x, Dec 2026; Credible app archived 2025) | Moderate fit |

---

### 1. OWF Multipaz (OpenWallet Foundation)

**Repository:** [`openwallet-foundation/multipaz`](https://github.com/openwallet-foundation/multipaz) (formerly `openwallet-foundation-labs/identity-credential`; OWF Growth-stage project, listed as Growth on the OWF project page in Dec 2026); standalone apps in [`multipaz-wallet`](https://github.com/openwallet-foundation/multipaz-wallet) and [`multipaz-identity-reader`](https://github.com/openwallet-foundation/multipaz-identity-reader)  
**Origin:** Originally Google's Android Identity Credential library; contributed to OWF Labs in 2023. Google stated in Sept 2026 that Multipaz is a foundational component of Google Wallet and of the EUDI reference wallet.

**What it is:** Kotlin Multiplatform libraries providing core building blocks for ISO mdoc and IETF SD-JWT VC credential management (it does not implement the W3C VC Data Model; W3C involvement is via the Digital Credentials API). Includes proximity presentment (BLE/NFC per ISO 18013-5) and remote presentment via OpenID4VP / ISO 18013-7. Targets Android, iOS, Linux/JVM, web and server-side environments from a shared codebase.

**Strengths for AOSP head units:**
- Written in Kotlin — the native language for AOSP app development; minimal porting overhead
- Android support (`AndroidKeystoreSecureArea` in the core library) uses Android Keystore/StrongBox for hardware-backed key storage, and Android BLE/NFC APIs directly — no GAS dependency
- Supports ISO 18013-5 proximity presentment natively, which is the protocol for roadside/weigh-station presentation scenarios
- Covers ISO 18013-7:2025 (Digital Credentials API binding) for when GAS is present
- Zero-knowledge proof support (Google Longfellow-ZK integration) for privacy-preserving selective disclosure
- The current README lists `multipaz-nci` (NFC Controller Interface stack with a Linux I2C transport) and `multipaz-bthci` (user-space BLE HCI/GATT stack with Linux sockets) for embedded Linux; these are relevant to non-Android IVI platforms, though not exercised on head units
- OWF governance means no single-vendor lock-in; royalty-free

**Weaknesses:**
- Pre-1.0 (API and storage formats subject to change); 1.0 expected late 2026 or early 2027
- No W3C VC Data Model (JSON-LD) support — COVESA VVC credentials would need to be issued as SD-JWT VC or mdoc, or the library extended
- No head-unit–specific adaptations yet; proximity presentment assumes a handheld form factor (screen, NFC reader at user height)
- UX limited to Compose components (`multipaz-compose`) and a phone-oriented `multipaz-wallet` app; the COVESA AOSP group would need to build a head-unit wallet application on top
- Kotlin Multiplatform maturity on iOS/embedded is still evolving; Android path is solid

**Verdict:** The strongest technical foundation for a COVESA AOSP wallet library. The COVESA AOSP SDK model (adding libraries to a shared collection) maps directly onto Multipaz's architecture. The pre-1.0 status is a risk but the timeline aligns with a realistic COVESA development horizon.

---

### 2. EU Digital Identity Wallet (EUDI) Reference Implementation

**Repository:** [`eu-digital-identity-wallet/eudi-app-android-wallet-ui`](https://github.com/eu-digital-identity-wallet/eudi-app-android-wallet-ui) and associated libraries such as [`eudi-lib-android-wallet-core`](https://github.com/eu-digital-identity-wallet/eudi-lib-android-wallet-core)  
**Governance:** European Commission; libraries under Apache 2.0, the wallet UI app under EUPL-1.2

**What it is:** The official Android reference implementation for eIDAS 2.0 compliance. Comprises a wallet UI app and modular Android libraries (`eudi-lib-android-wallet-core`, which now also contains the former `eudi-lib-android-iso18013-data-transfer`, and `eudi-lib-android-verifier-core`); the libraries build on Multipaz. Supports mdoc and SD-JWT VC, not W3C VC Data Model credentials. It is the basis for the Large Scale Pilots and national wallet implementations; the repository itself is not offered as production software.

**Strengths for AOSP head units:**
- Well-exercised Android code with active EU government backing; the libraries wrap Multipaz with EUDI-specific issuance, presentation and trust handling
- Strongest eIDAS 2.0 / EUDIW alignment — if EU fleet vehicles must present EUDIW-compatible credentials, this is the reference implementation to build from
- Modular: the core library layer can be extracted from the phone UI and embedded in a head unit app
- OpenID4VCI + OpenID4VP implemented and tested in real deployments

**Weaknesses:**
- Architecturally phone-centric; the UI shell assumes a touchscreen smartphone, not a vehicle display or ambient/voice interaction
- Regulatory focus is EU identity documents (PID, mDL); no W3C VC Data Model support, so fleet and commercial vehicle credential types (USDOT, IFTA, VVC) are out of scope without extension
- GAS-independence not a design goal — tested primarily on standard Android devices with Play Services; adaptation for GAS-free AOSP requires validation
- EC governance moves at regulatory pace; adding COVESA VVC credential types would require either forking or upstream contribution with EU Commission alignment

**Verdict:** Well-suited as the eIDAS 2.0 compliance layer for EU-deployed vehicles. Less suited as a general-purpose fleet credential wallet without significant extension. Best used as a library dependency for the EU jurisdiction slice, not as the primary wallet architecture.

---

### 3. Procivis One

**Repository:** [`procivis/one-wallet`](https://github.com/procivis/one-wallet) and [`procivis/one-core`](https://github.com/procivis/one-core)  
**Governance:** Procivis AG (Swiss); Apache 2.0

**What it is:** A full-stack open-source digital identity platform: Rust-based core (one-core) providing credential issuance, holding, and verification, with a React Native SDK and wallet app on top. Aligned with eIDAS 2.0. Apache 2.0 licensed.

**Strengths for AOSP head units:**
- Rust core is portable to constrained environments; could be compiled for embedded Android without the full React Native layer
- Broad credential format support (ISO 18013-5 mdoc, SD-JWT VC, W3C VC as JSON-LD and JWT) out of the box
- eIDAS 2.0 alignment and production experience in the Swiss public sector (City of Zug live credentials since 2024; interoperability-tested with the federal swiyu wallet)
- Apache 2.0 license with no CLA requirement

**Weaknesses:**
- React Native UI layer is not appropriate for automotive head units; OEMs would need to replace it entirely with an AOSP-native UI
- Rust-on-Android build chain adds complexity for COVESA AOSP integration compared to a Kotlin-native library
- Hardware key storage (Android Keystore/StrongBox, Secure Enclave, HSM) is in the open-source core, but the automotive head-unit configuration has not been exercised
- Swiss-government–centric development priorities; automotive credential types not represented in the roadmap

**Verdict:** The Rust core is technically sound and could underpin an embedded wallet. But the architectural split between Rust core and React Native UX means more integration work than Multipaz for AOSP head units. Best suited if a cross-platform (Android + non-Android IVI OS) wallet is required.

---

### 4. OWF Bifold Wallet

**Repository:** [`digital-credential-frameworks/bifold-wallet`](https://github.com/digital-credential-frameworks/bifold-wallet) (the former `openwallet-foundation/bifold-wallet` URL redirects)  
**Governance:** formerly an OpenWallet Foundation project; Apache 2.0. The Digital Credential Frameworks organization lists Bifold among its sub-projects  
**Origin:** Hyperledger Aries Bifold

**What it is:** A React Native mobile agent built on OWF Credo-ts (TypeScript), targeting Hyperledger Aries / AnonCreds, W3C VC, SD-JWT VC and (via Credo's mdoc module) ISO 18013-5/-7 ecosystems. Designed for person-held identity wallets in government and enterprise contexts. Bifold was removed from the OWF active project roster in June 2026; development continues on GitHub (v3.1.6, 3 Dec 2026).

**Strengths for AOSP head units:**
- Active community; production deployment as BC Wallet (Government of British Columbia), which BC is now folding into its BC Services Card app
- Strong DIDComm v2 + AnonCreds support, which is relevant if the issuer ecosystem uses Hyperledger-stack issuers
- React Native allows a single codebase across Android and iOS if dual-platform support is needed

**Weaknesses:**
- React Native is a poor fit for automotive head unit deployment: heavy JavaScript runtime, assumes phone UX paradigms (touch, notifications, biometric auth), not designed for ambient or voice interaction
- AnonCreds / Aries DIDComm lineage; ISO mdoc and OpenID4VP 1.0 support arrived later via Credo and is less proven than in Multipaz
- Wallet unlock key is derived via react-native-keychain; hardware-backed (Keystore/Secure Enclave) keys are used only for OID4VC credential binding via `expo-secure-environment`
- No automotive credential types; community focus is government ID and enterprise HR credentials
- GAS-free AOSP not tested; React Native on AOSP without Play Services has known limitations

**Verdict:** Not recommended as the primary wallet for an AOSP head unit. The Aries/AnonCreds lineage and phone-first UX are misaligned with head-unit needs, and its governance is in transition (out of the OWF roster, moving with Credo and ACA-Py toward an LFDT home). React Native on non-GAS AOSP is a significant engineering risk. Consider only if interoperability with an existing Hyperledger Aries issuer ecosystem is a hard requirement.

---

### 5. SpruceID / SpruceKit Mobile

**Repositories:** [`spruceid/sprucekit-mobile`](https://github.com/spruceid/sprucekit-mobile) (Rust core with Kotlin and Swift SDKs and a sample "Showcase" app), [`spruceid/ssi`](https://github.com/spruceid/ssi), `spruceid/openid4vp`. The earlier `spruceid/wallet` (Credible, Flutter), `spruceid/mobile-sdk-*` and `spruceid/didkit` repositories are archived (2025).  
**Governance:** Spruce Systems, Inc.; Apache 2.0 (Rust crates MIT/Apache 2.0)  

**What it is:** A family of open-source libraries covering W3C VC, DIDs, ISO 18013-5 mDL, SD-JWT and OpenID4VP, with native Kotlin and Swift bindings over a Rust core. SpruceID built the CA DMV Wallet app and has been a significant contributor to mDL interoperability work with AAMVA, NIST, Google, Panasonic, Samsung, and CA DMV. The current `sprucekit-mobile` README describes it as pre-audit, exploratory work.

**Strengths for AOSP head units:**
- Rust libraries (`ssi`, `sprucekit-mobile` core) compile to native Android — no React Native or Flutter runtime required
- Strong track record in mDL / ISO 18013-5 interoperability; the CA DMV Wallet was built by SpruceID
- OpenID4VP implementation is well-tested; used in production government identity programs
- Apache 2.0 / MIT licensing; no CLA
- Actively engaged with AAMVA and state DMV programs — relevant given CA DMV's COVESA VVC involvement

**Weaknesses:**
- The reference app is phone-first; AOSP-native UX must be written
- `sprucekit-mobile` is pre-1.0 and not yet security-audited; several predecessor repositories were archived within a year, so API stability is a risk
- DID method support is broad but opinionated (heavy `did:key`, `did:web`); some COVESA VVC use cases may require additional DID method registration
- Company-controlled project (Spruce Systems) rather than foundation-governed; roadmap depends on commercial priorities
- Less direct community overlap with COVESA than OWF projects

**Verdict:** SpruceID has the strongest government mDL deployment track record of any vendor here (CA DMV Wallet), but its current open-source mobile stack is pre-1.0 and unaudited. For a COVESA AOSP wallet where CA DMV interoperability is a near-term requirement, SpruceID's Rust libraries are worth evaluating as a dependency even if Multipaz is the primary framework.

---

### Recommended Architecture

Given the constraints of GAS-free AOSP, COVESA governance, and the credential types required:

**Primary foundation:** OWF Multipaz (Kotlin Multiplatform) as the COVESA AOSP SDK wallet library — Android-native, OWF-governed, ISO 18013-5/7 + OpenID4VP, hardware keystore integration.

**EU compliance layer:** EUDI library set (`eudi-lib-android-wallet-core`) as a dependency for eIDAS 2.0 attestation types; keeps EU jurisdiction credentials conformant without rebuilding that work.

**mDL / government credential interoperability:** SpruceID Rust libraries where CA DMV or AAMVA interoperability is the immediate requirement, noting that both Multipaz and SpruceKit Mobile are pre-1.0.

**W3C VC Data Model support:** None of Multipaz, the EUDI libraries or SpruceKit Mobile alone covers COVESA VVC credentials expressed as W3C VC 2.0 JSON-LD. Either VVC credentials are also profiled as SD-JWT VC (an IETF format that competes with, rather than complements, W3C's own JOSE/COSE securing), or a JSON-LD/Data Integrity verifier (e.g. from [Credo](https://github.com/digital-credential-frameworks/credo-ts), [walt.id](https://github.com/walt-id/waltid-identity), Procivis One, [SpruceID `ssi`](https://github.com/spruceid/ssi) or [Digital Bazaar's libraries](https://github.com/digitalbazaar/vc)) is added alongside Multipaz. Note that Data Integrity and the EdDSA and ECDSA cryptosuites are due for a quick republication with safer algorithms, so pin versions and track it. Other W3C VC implementations, including [Veramo](https://github.com/decentralized-identity/veramo) (DIF, Apache-2.0) and MOSIP's [Inji](https://github.com/inji/inji-wallet) (MIT), are listed in the completeness analysis.

**COVESA In-Car Wallet alignment:** The payment and orchestration layer (toll, parking, EV) developed by the In-Car Wallet project should be integrated as the transaction layer sitting above the VC wallet layer — the VC wallet provides identity and credential management; In-Car Wallet provides payment orchestration and UX.

---

## VC Exchange Models

Three distinct exchange models apply across the use cases below. Many use cases support more than one; the right choice depends on connectivity, latency, privacy requirements, and the nature of the verifier.

---

### Model A: Direct (Device-to-Device)

The vehicle head unit wallet and a reader or peer device exchange credentials directly over a local radio channel — no internet connectivity required at exchange time. This is the same architectural pattern regardless of radio technology; the two sub-modes differ in operational parameters (range, speed, hardware), not in fundamental structure.

#### Sub-mode A1: Short-range (BLE / NFC / QR)

The reader — an officer's handheld scanner, a weigh station fixed terminal, a charging station controller, a parking gate — engages the head unit via NFC tap, QR code scan, or BLE using ISO 18013-5 device engagement protocols. Range is ~4 cm (NFC) to ~10 m (BLE); the vehicle must be stationary or near-stop.

*Standards:* ISO 18013-5 engagement + BLE data transfer; OpenID4VP 1.0; Bitstring Status List (cached revocation).

#### Sub-mode A2: Extended-range / high-speed (C-V2X PC5 Sidelink)

The head unit and a Roadside Unit (RSU), police vehicle terminal, or port gantry exchange credentials over the 5.9 GHz NR-V2X PC5 sidelink. Typical range is on the order of 50–300 m (5GAA evaluations use ~220 m) and 3GPP TS 22.186 requirements span 3–100 ms latency by use case, with ~20 ms typical for cooperative awareness; the 3GPP requirement covers absolute vehicle speeds up to 250 km/h (500 km/h relative). No cellular network is involved — it is a direct radio link, making it the same class of exchange as A1 but freed from the proximity and low-speed constraints of BLE/NFC.

Under 3GPP NR-V2X (Release 16/17), the PC5 sidelink supports three transmission modes — broadcast (unsuitable for VC due to privacy exposure), groupcast (useful for port clusters and convoys), and unicast (a bidirectional, authenticated session between two UEs, the mode relevant to VC exchange). Over a unicast PC5 session the vehicle can transmit: (1) a **VC URI** pointing to its credential endpoint for out-of-band retrieval; (2) a **compact VC or VP directly** (SD-JWT VC or ISO mdoc, within NR-V2X payload limits — compact formats preferred); or (3) respond to a **VP request from the RSU** mirroring the QR-initiated flow in ISO 18013-7 but using the sidelink radio as transport.

**V2X security layer vs. VC application layer:** IEEE 1609.2 / ETSI C-ITS SCMS pseudonym certificates authenticate V2X messages at the radio layer but carry no identity claims. The two layers are complementary:

| Layer | Technology | Provides | Lacks |
|---|---|---|---|
| V2X transport auth | IEEE 1609.2 SCMS pseudonym cert | Message authenticity; sender anonymized | Identity claims (registration, insurance, cargo); no holder binding to a specific vehicle |
| Application VC | W3C VC / SD-JWT / ISO mdoc | Structured identity and authorization claims | Transport security; does not replace SCMS |

The pseudonym certificate tells the RSU "this message came from a legitimate V2X device." The VC tells the RSU "this specific vehicle has a valid registration, is insured by X, and is authorized to carry hazmat cargo." Both are needed.

*Standards (current):* 3GPP NR-V2X Release 16/17; IEEE 1609.2 / 1609.2.1-2026; ETSI EN 302 636-x; SAE J2735; 5GAA SCMS Certificate Policy (July 2025).
*Standards (gaps):* No current standard defines VC payload types for SAE J2735 / ETSI ITS messages; no OpenID4VP profile exists for PC5 unicast transport; no trust federation mechanism links SCMS trust anchors to VC issuer trust anchors. These three gaps must be resolved before interoperable deployment is possible — COVESA, 5GAA, and 3GPP SA6 are the natural homes for the work.

**Operational differences between A1 and A2:**

| | A1 (BLE/NFC/QR) | A2 (C-V2X PC5) |
|---|---|---|
| Range | ~4 cm – 10 m | 50 – 300 m |
| Vehicle speed | Stationary / near-stop | Up to 250 km/h |
| VC protocol | ISO 18013-5 (specified) | Not yet standardized |
| Reader hardware | NFC reader / QR scanner | NR-V2X RSU or V2X-equipped vehicle |
| Transport auth | None / TLS binding | IEEE 1609.2 SCMS pseudonym cert |
| Deployed infrastructure | Widely available | Limited NR-V2X RSU deployments (2026) |

**Shared strengths (both sub-modes):**
- Works without internet — critical in remote corridors, tunnels, and congested enforcement zones
- No third-party cloud observes the exchange; strong privacy
- Cached revocation data (Bitstring Status List) enables offline verification with acceptable staleness window
- Verifier-initiated engagement; the vehicle does not silently expose credentials

**Additional strengths of A2 (C-V2X):**
- Enables credential exchange without stopping — border lanes, weigh station approaches, toll gantries, moving roadside stops (V2V)
- RSU infrastructure is dual-purpose: same hardware serves traffic safety messages (SPaT, MAP) and VC verification
- SCMS trust anchor can vouch for VC issuers, creating a coherent chain from radio layer to application layer

**Shared weaknesses:**
- Real-time revocation requires a network fetch; cached data introduces a staleness window
- Holder-binding to a vehicle (rather than a person) requires adaptation of ISO 18013-5 engagement assumptions (antenna placement, QR display location, pairing model)

**Additional weaknesses of A2 (C-V2X):**
- NR-V2X PC5 unicast requires a link-establishment handshake before data exchange (tens to a few hundred milliseconds in published evaluations); not suitable for sub-100 ms pass-through
- LTE-V2X (Release 14, widely deployed) supports only broadcast sidelink, not unicast — unicast requires NR-V2X (Release 16+) RSUs, which are not yet widely deployed as of 2026
- Head units require a dedicated C-V2X modem (e.g., Qualcomm 9150 C-V2X) in addition to the cellular modem; not all non-GAS AOSP vehicles will have this
- Privacy risk: a unique VC (VIN-linked claims) over V2X radio is linkable across RSUs even with SCMS pseudonym rotation; selective disclosure and short-lived tokens are important mitigations

**A2 venue-specific scenarios:**

*Law enforcement V2V (moving roadside stop):* A police vehicle initiates a unicast PC5 session with a target vehicle's head unit while both are in motion, exchanging a signed VP at highway speed while pacing. The officer's terminal forwards the VP to the MDT for NCIC/CJIS lookup (combining A2 with Model B).

*Border crossing approach lane:* RSUs 200–500 m before the booth initiate a PC5 unicast request. The vehicle assembles and signs a selective disclosure VP (vehicle identity, cargo manifest, customs bond). The officer's terminal receives the pre-verified VP before the vehicle reaches the booth.

*Port of entry hub (Long Beach, Rotterdam):* RSUs at gate lanes authenticate truck credentials (USDOT, cargo, hazmat endorsement) via PC5 unicast or groupcast as the vehicle approaches at low speed. The gate system pre-stages a lane assignment before the barrier.

*Weigh station bypass (PrePass evolution):* Rather than a transponder binary signal, the vehicle transmits a compact signed VC in the approach corridor via PC5 unicast. The enforcement system verifies compliance and sends the bypass/pull-in decision to the vehicle before the loop decision point.

**Best suited for:** UC-1 (A1 stationary, A2 moving V2V), UC-2 (A2 border lane), UC-10 (A1 over ISO 15118 PLC), UC-11 (A1 DSRC, A2 NR-V2X gantry), UC-12 (A1), UC-14 (A1), UC-17 (A1 gate NFC, A2 port approach), UC-19 (A1 stop, A2 weigh station approach), UC-20 (A1 booth, A2 lane pre-check).

---

### Model B: Cloud-to-Client

A cloud service initiates or responds to a credential exchange with the vehicle head unit as the client endpoint. Two sub-patterns:

**Issuance (push):** A cloud issuer — insurer, fleet manager, DMV — delivers a new or updated VC to the head unit wallet via OpenID4VCI or the **W3C VC API** over HTTPS. The head unit is the holder. This is how the POI credential gets into the wallet in the first place, and how fleet assignment credentials are provisioned at scale. The W3C VC API (W3C CCG Community Report) defines a standardized HTTP interface for credential issuance and presentation; CA DMV's [OpenCred](https://github.com/stateofca/opencred) verifier supports it alongside OpenID4VP. The W3C VC Working Group's [VCALM](https://www.w3.org/TR/vcalm-1.0/) (Working Draft) complements the VC API with HTTP APIs for issue, verify and exchange; it is not a replacement for it. OpenID4VCI (OpenID Foundation Final, 16 Sept 2025) is the parallel issuance protocol and, like OpenID4VP (Final, July 2025), carries W3C VC, SD-JWT VC and mdoc. Both are viable — implementors should choose based on ecosystem alignment (W3C VC API for COVESA VVC / CA DMV integration; OpenID4VCI for broader OpenID4VP ecosystem interop).

**Presentation request (pull):** A cloud-connected verifier sends an OpenID4VP presentation request to the vehicle over a network channel; the head unit wallet responds with a signed verifiable presentation. The canonical example in this document is the police Mobile Data Terminal (MDT): the officer's MDT is a ruggedized computer connected to law enforcement cloud systems — CJIS, NCIC, and the state DMV — via secure cellular. Rather than carrying a proximity NFC reader, the officer sends a presentation request from the MDT to the vehicle's registered network endpoint. The vehicle's head unit wallet processes the request, applies the requested selective disclosure, and responds with a signed VP. The MDT receives the VP, verifies the signature locally, and can simultaneously forward it to NCIC or a state DMV lookup for cross-reference against outstanding warrants or suspended licenses. This approach reaches vehicles before an officer has left their cruiser, and works even if the officer's reader hardware is unavailable.

**Strengths:**
- No specialized reader hardware required — any networked device can act as a verifier
- Enables proactive issuance: insurers can push an updated POI VC to all fleet vehicles automatically at renewal, without each driver initiating a request
- Presentation requests can be initiated from any networked location, before physical proximity — supports pre-clearance, pre-dispatch, and remote compliance checks
- Audit trail is created at the cloud level, useful for compliance reporting and dispute resolution
- Works for use cases where physical proximity is impractical (vehicle is still en route to a checkpoint)

**Weaknesses:**
- Requires reliable network connectivity at the vehicle — cellular dead zones, tunnels, and remote routes break the flow; not a fallback for offline scenarios
- Introduces a network-exposed endpoint on the vehicle — an attack surface that direct exchange does not have; the vehicle's DID service endpoint must be secured and authenticated
- Network latency adds 1–10 seconds compared to proximity exchange; at highway speed, this matters for toll
- Requires the vehicle to have a stable, resolvable identifier — a DID with a publicly reachable service endpoint, or a registered fleet telematics address — neither of which is yet standardized for AOSP head units
- Privacy implications: the verifier's cloud system learns which vehicle is being queried, from where, and when; this is more exposure than a proximity-only exchange where no third party observes the transaction
- Legal and procedural questions in law enforcement contexts: some jurisdictions require that the driver be present and aware when credentials are presented; an invisible remote request may raise Fourth Amendment (US) or GDPR (EU) issues depending on jurisdiction

**Best suited for:** UC-4 (fleet assignment issuance), UC-5 (POI issuance), UC-9 (UBI issuance and renewal submission), UC-1 (MDT scenario as an alternative to proximity), UC-16 (cross-fleet driver credential issuance), UC-18 (EUDIW issuance from member state provider).

---

### Model C: Cloud-to-Cloud (Machine-to-Machine)

Backend systems exchange VCs or verifiable presentations without direct vehicle or driver involvement at exchange time. The vehicle's credentials have been delivered to a cloud intermediary — a fleet telematics platform, an insurer portal, a DMV registry — and the exchange happens between those backends. The vehicle's signed VC acts as a portable trust artifact that backends can verify independently.

This model is particularly well-suited to the eFNOL flow: the head unit generates and signs the incident VC at the moment of collision, then transmits it to the insurer's `fnolEndpoint`. From that point on, the insurer's backend can exchange the VC with a reinsurer, a body shop network, a law firm, or a government road safety authority — all cloud-to-cloud, with the vehicle's cryptographic signature providing provenance at every step. Similarly, border pre-clearance is cloud-to-cloud: the fleet telematics platform submits a compliance credential bundle to CBP's Automated Commercial Environment (ACE) hours before the truck reaches the crossing; the truck arrives to a pre-cleared signal rather than a manual inspection.

**Strengths:**
- No vehicle connectivity required at exchange time — the credential was delivered earlier and the exchange happens on the backend
- High throughput: a fleet operator can simultaneously pre-clear hundreds of vehicles against a shipper's compliance system, a customs authority, or an insurance underwriter
- Natural fit for batch regulatory reporting: FMCSA HOS submission, IFTA tax filing, emissions compliance — none of which need real-time vehicle involvement
- Reduces point-of-service latency: pre-clearance before arrival eliminates wait at weigh station or border booth
- Enables long-running multi-party workflows: title transfer, cargo contracts, insurance claims — none of which need the vehicle to be active after initial signing

**Weaknesses:**
- The vehicle is not a party to the exchange at the time it occurs — it cannot apply selective disclosure in real time, request consent, or observe what is shared; consent and disclosure scope must be encoded in the credential at issuance time
- The VC held in a cloud system is a copy; if the original is revoked and the cloud copy is stale, the verifier may act on an invalid credential — requires robust, near-real-time revocation propagation to all intermediaries
- The vehicle's signed credential must have been registered or published in advance, which requires an ecosystem of VC registries or fleet identity directories that is still nascent
- The cloud intermediary becomes a trust point: if it is compromised, forged verifiable presentations could be submitted in the vehicle's name; the cryptographic binding of the credential to the vehicle's TEE-backed key provides some protection, but the intermediary's custody of the VC is a risk
- Regulatory frameworks for machine-to-machine VC exchange in fleet contexts are undeveloped; it is unclear whether a cloud-submitted VC satisfies the same legal evidentiary standard as a directly-presented one in all jurisdictions

**Best suited for:** UC-6 (eFNOL submission to insurer), UC-7 (theft alert to insurer/law enforcement), UC-8 (eCall insurance channel), UC-15 (HOS log submission to FMCSA), UC-19 (pre-dispatch compliance submission to shipper), UC-20 (advance customs declaration), UC-3 (title transfer between DMV and buyer's wallet).

---

### Information Flow Diagrams

The following ASCII diagrams show the credential exchange flow for each model. In all cases the vehicle's VC wallet holds credentials in TEE-backed storage on the AOSP head unit.

---

#### Model A1: Direct — Short-range (BLE/NFC/QR)

```
  Vehicle Head Unit
  ┌────────────────────────┐
  │  VC Wallet (TEE)       │
  │  registration VC       │  ← 1. Officer presents QR / NFC tap
  │  POI VC                │  → 2. Head unit engages BLE
  │  mDL (relayed from     │  ← 3. VP request (selective fields)
  │        phone via BLE)  │  → 4. Head unit signs and returns VP
  └────────────────────────┘  ← 5. Verify sig locally; display result

  Reader: officer handheld / weigh station terminal / parking gate
  Range: ~4 cm (NFC) to ~10 m (BLE)   Vehicle speed: stationary

  No internet required. Revocation: cached Bitstring Status List.
```

*Standards:* ISO 18013-5 engagement + BLE data transfer; OpenID4VP 1.0.

---

#### Model A2: Direct — Extended-range (C-V2X PC5 Sidelink)

```
  Infrastructure RSU scenario (border lane / weigh station / port gate)

  Vehicle approaching at speed
  ┌────────────────────────────────────┐
  │  C-V2X modem (PC5) + VC Wallet    │
  │                                    │  5.9 GHz PC5 unicast (~200 m range)
  │  ← VP request from RSU            │  IEEE 1609.2 SCMS pseudonym cert
  │  → signed selective VP            │  + SD-JWT VC payload
  └────────────────────────────────────┘

       ┌──────────────────────────────────────────────────┐
       │  RSU at border / port / weigh station            │
       │  1. Broadcast VP request (OID4VP-over-V2X)       │
       │  2. Receive signed VP over sidelink              │
       │  3. Verify IEEE 1609.2 transport sig             │
       │  4. Verify VC issuer sig (cached public key)     │
       │  5. Check revocation (cached status list)        │
       │  6. Send result → officer terminal / gate ctrl   │
       └──────────────────────────────────────────────────┘
  Vehicle reaches booth already pre-verified.

  V2V scenario (police vehicle pacing target at highway speed)

  ┌───────────────────────┐  PC5 unicast   ┌───────────────────────┐
  │  Police Vehicle       │ ─────────────► │  Target Vehicle       │
  │  V2X terminal + MDT   │  VP request    │  Head Unit VC Wallet  │
  │                       │ ◄───────────── │  signs selective VP   │
  │  verify VP; fwd NCIC  │  SD-JWT VP     │  (TEE-signed)         │
  └───────────────────────┘                └───────────────────────┘

  Layer stack (both scenarios):
  ┌─────────────────────────────────────────────┐
  │  Application: W3C VP / SD-JWT VC / VC URI   │  ← COVESA VVC types
  ├─────────────────────────────────────────────┤
  │  Session: OpenID4VP (V2X profile — gap)     │  ← needs standardization
  ├─────────────────────────────────────────────┤
  │  Transport auth: IEEE 1609.2 SCMS cert      │  ← existing V2X PKI
  ├─────────────────────────────────────────────┤
  │  Radio: 3GPP NR-V2X PC5 (5.9 GHz)          │  ← existing 3GPP/5GAA
  └─────────────────────────────────────────────┘
```

*Standards:* 3GPP NR-V2X Release 16/17; IEEE 1609.2/1609.2.1; ETSI EN 302 636-x; SAE J2735; 5GAA SCMS Certificate Policy; OpenID4VP 1.0 (profile adaptation needed); W3C VC v2.0 / SD-JWT VC.

---

#### Model B: Cloud-to-Client (Issuance push / MDT pull)

```
  ISSUANCE (push)
  ┌──────────────┐   OpenID4VCI    ┌──────────────────────┐
  │  DMV /       │ ──────────────► │  Head Unit VC Wallet │
  │  Insurer     │  (HTTPS/TLS)    │  (TEE storage)       │
  │  Backend     │                 └──────────────────────┘
  └──────────────┘

  PRESENTATION (pull — police MDT scenario)
  ┌──────────────┐  OID4VP request  ┌──────────────────────┐
  │  Officer MDT │ ───────────────► │  Head Unit VC Wallet │
  │  (CJIS net)  │  (vehicle DID    │                      │
  │              │   service EP)    │  signs selective VP  │
  │              │ ◄─────────────── │                      │
  │  verify VP   │   signed VP      └──────────────────────┘
  │  fwd to NCIC │
  └──────┬───────┘
         │ NCIC / state DMV
         ▼  lookup (C2C)
  ┌──────────────┐
  │  Law Enf.    │
  │  Cloud (CJIS)│
  └──────────────┘
```

*Standards:* OpenID4VCI 1.0 (issuance); OpenID4VP 1.0 (presentation); W3C DID service endpoints; CJIS Security Policy (law enforcement network).

---

#### Model C: Cloud-to-Cloud (Machine-to-Machine)

```
  eFNOL example

  ┌──────────────────────────────┐
  │  Vehicle (collision event)   │
  │  ┌────────────────────────┐  │
  │  │  VSS sensors →         │  │  autonomous POST
  │  │  signed incident VC    │──┼──────────────────────────────►
  │  │  (TEE-signed, VIN DID) │  │                    ┌──────────────────┐
  │  └────────────────────────┘  │                    │  Insurer backend │
  └──────────────────────────────┘                    │  (fnolEndpoint)  │
                                                      └────────┬─────────┘
                                                               │ forward VC
                                         ┌─────────────────────┤
                                         ▼                     ▼
                                  ┌────────────┐     ┌──────────────────┐
                                  │ Reinsurer  │     │  Repair Network  │
                                  │  backend   │     │  / Road Safety   │
                                  └────────────┘     │  Authority       │
                                                     └──────────────────┘

  Border pre-clearance example

  ┌────────────────────┐  credential bundle VP   ┌─────────────────────┐
  │  Fleet Telematics  │ ───────────────────────► │  CBP ACE / EU       │
  │  Platform          │  (hours before arrival)  │  Customs EDI        │
  └────────────────────┘                          └──────────┬──────────┘
                                                             │ pre-clear decision
                                                             ▼
                                                  ┌──────────────────────┐
                                                  │  Border booth:       │
                                                  │  confirm/spot-check  │
                                                  │  (proximity or V2X)  │
                                                  └──────────────────────┘
```

*Standards:* W3C VC v2.0; OpenID4VP 1.0; COVESA VVC fnolEndpoint; WCO data model; CBP ACE APIs.

---

### Summary: Exchange Model by Use Case

| UC | Name | Direct A1 (BLE/NFC) | Direct A2 (C-V2X) | Cloud-to-Client (B) | Cloud-to-Cloud (C) | Primary |
|---|---|---|---|---|---|---|
| UC-1 | Roadside Credential Presentation | ✓ (stationary) | ✓ (V2V moving) | ✓ (MDT) | — | A1 or A2 or B |
| UC-2 | Cross-Jurisdiction Presentation | ✓ | ✓ (border lane) | — | ✓ (pre-declaration) | C + A2 |
| UC-3 | Digital Vehicle Title Transfer | — | — | ✓ (issuance) | ✓ (DMV registry) | C |
| UC-4 | Vehicle Assignment Credential | — | — | ✓ (issuance) | — | B |
| UC-5 | Proof of Insurance Credential | — | — | ✓ (issuance) | ✓ (DMV renewal) | B |
| UC-6 | Automated eFNOL | — | — | — | ✓ | C |
| UC-7 | Theft Alert VC | — | — | — | ✓ | C |
| UC-8 | eCall Bridge | — | — | — | ✓ | C |
| UC-9 | UBI Credential | — | — | ✓ (issuance + renewal) | ✓ (telematics) | B + C |
| UC-10 | ISO 15118 Plug & Charge | ✓ (PLC) | — | ✓ (provisioning) | — | A1 |
| UC-11 | Toll Payment | ✓ (DSRC) | ✓ (gantry) | ✓ (cellular) | ✓ (fleet) | A1 or A2 |
| UC-12 | Parking | ✓ | — | ✓ (permit) | — | A1 |
| UC-13 | Fuel and Proximity Retail | ✓ | — | ✓ | — | A1 + B |
| UC-14 | mDL Driver Authentication | ✓ | — | ✓ (revocation) | — | A1 |
| UC-15 | ELD / HOS Driver Identity | — | — | — | ✓ (FMCSA) | C |
| UC-16 | Cross-Fleet Driver Credential | ✓ | — | ✓ (issuance) | — | A1 + B |
| UC-17 | Cargo Endorsement Verification | ✓ (gate NFC) | ✓ (port approach) | ✓ (logistics API) | — | A1 or A2 |
| UC-18 | eIDAS 2.0 / EUDIW Compliance | ✓ | — | ✓ (issuance) | ✓ (regulatory) | A1 + B + C |
| UC-19 | Fleet Compliance Bundle | ✓ (stationary) | ✓ (weigh station) | — | ✓ (pre-dispatch) | C + A2 |
| UC-20 | Commercial Vehicle Border Pre-Clearance | ✓ (booth) | ✓ (lane approach) | — | ✓ (advance) | C + A2 |

---

## VSS Data in Verifiable Credentials

COVESA's Vehicle Signal Specification (VSS) defines a standardized, hierarchical tree of named signals describing vehicle state — speed, acceleration, GPS position, odometer, fuel level, tire pressure, airbag deployment status, engine diagnostics, driver behavior metrics, and more. VSS signals are identified by dot-notation paths (e.g., `Vehicle.Speed`, `Vehicle.ADAS.ABS.IsEngaged`, `Vehicle.CurrentLocation.Latitude`) and carry typed values with defined units. Signal paths below follow VSS 6.1 (Sept 2026); note that the `Vehicle.OBD` branch was removed in VSS 6.0 (available only as an overlay) and a new `Vehicle.Safety` branch (`Rollover`, `IsFire`, `IsSubmersed`, and others) was added in 6.1.

When vehicle data needs to accompany a VC — either as proof of what the vehicle was doing at a moment in time, or as the subject of a consent or insurance claim — there are two distinct integration patterns. Both are appropriate in different circumstances and are not mutually exclusive.

---

### Pattern 1: VSS Claims Embedded Inside a VC

VSS signal values are encoded directly as claims within the VC's credential subject. The VC issuer (typically the head unit's on-board wallet software, acting as a self-sovereign issuer on behalf of the vehicle DID) signs the entire payload, making the VSS data cryptographically bound to the vehicle identity and tamper-evident.

**Structure:** Each VSS signal becomes a claim key–value pair in the credential subject, using the VSS path as the claim name or mapped to a COVESA VVC vocabulary term:

```json
{
  "@context": ["https://www.w3.org/ns/credentials/v2", "https://covesa.org/vss/v1"],
  "type": ["VerifiableCredential", "VehicleIncidentCredential"],
  "issuer": "did:example:vehicle:VIN1234567890",
  "validFrom": "2026-08-12T14:32:01Z",
  "credentialSubject": {
    "id": "did:example:vehicle:VIN1234567890",
    "incidentTimestamp": "2026-08-12T14:31:58Z",
    "Vehicle.Speed": 72.4,
    "Vehicle.Acceleration.Longitudinal": -8.3,
    "Vehicle.CurrentLocation.Latitude": 37.4419,
    "Vehicle.CurrentLocation.Longitude": -122.1430,
    "Vehicle.Cabin.Seat.Row1.DriverSide.Airbag.IsDeployed": true,
    "Vehicle.Safety.Rollover": "NONE",
    "Vehicle.Chassis.Accelerator.PedalPosition": 0
  }
}
```

**When this is the right pattern:**

- **Incident VCs (eFNOL, UC-6):** The collision event is a single moment in time. A small set of VSS signals at the instant of impact — speed, acceleration, GPS, airbag status — are the legally relevant facts. Embedding them directly in the signed VC makes them inseparable from the vehicle's identity assertion; the insurer receives a single artifact that is self-describing, cryptographically signed, and immediately verifiable without a separate data channel.

- **Theft alert VCs (UC-7):** Location trajectory (a time-series of `Vehicle.CurrentLocation.*` samples) embedded as a claim array captures the vehicle's path from the moment unauthorized movement was detected. Small enough for a VC payload; legally significant as a signed, timestamped trail.

- **UBI consent and attestation VCs (UC-9):** Aggregate VSS-derived statistics — total miles (`Vehicle.TraveledDistance`), hard-braking event count, night-driving fraction — are enrolled as claims in the UBI attestation VC that the driver presents at renewal. Selective disclosure (SD-JWT VC, or ECDSA-SD and BBS for W3C Data Integrity credentials) allows the driver to reveal only the summary statistics the insurer is contractually entitled to, not the raw trip data.

- **EV charging session VCs (UC-10, fleet billing):** `Vehicle.Powertrain.TractionBattery.StateOfCharge.Current`, session start/end timestamps, and energy delivered can be embedded in the charging session VC, creating a verifiable receipt bound to the vehicle identity — useful for fleet cost allocation and tax credit documentation.

- **eCall bridge VC (UC-8):** The same signal snapshot as the FNOL case, delivered on the parallel insurer channel alongside the eCall PSAP notification.

**Design constraints for embedded VSS claims:**

- **Payload size:** VC payloads transmitted over BLE (ISO 18013-5) or C-V2X sidelink (Model A2) are constrained. A single-moment snapshot (8–15 VSS signals) is feasible; a multi-minute time series is not. For the proximity and V2X exchange models, compact formats (SD-JWT VC, CBOR-encoded mdoc) are preferable over JSON-LD for VSS claim payloads.
- **Claim namespace:** VSS paths should be declared in a `@context` extension (`https://covesa.org/vss/v1` or equivalent) so verifiers can resolve the semantics without ambiguity. COVESA VVC is the natural home for registering these claim types.
- **Attestation chain:** The head unit wallet is the self-sovereign issuer of the VSS-containing VC, using the vehicle's TEE-backed DID key. An attached telematics device (e.g., a GO device) can co-sign as a second endorser, attesting that the sensor values were calibrated and unmodified at the time of capture — important for legal evidentiary weight.
- **Selective disclosure:** VSS claims in an SD-JWT VC can be individually blinded, allowing a driver to prove "my speed was below the limit" without revealing the exact value, or to prove an airbag deployed without exposing GPS coordinates.

---

### Pattern 2: VC + Separate VSS Payload (Dual-Channel)

The VC and the VSS data travel as distinct artifacts. The VC is a lightweight authorization or consent token — it identifies the vehicle, asserts what data may be shared, defines the scope of consent, and carries a reference (hash or URI) to the VSS data. The VSS data itself is delivered via a separate channel appropriate to its volume and timing: a COVESA VISS WebSocket stream, a W3C SSEP feed, a telematics platform API, or a compressed archive.

**Why a separate channel:**

Some VSS use cases involve data volumes or streaming patterns that do not fit inside a VC payload:

- A 30-minute trip log at 10 Hz sampling across 20 signals is hundreds of thousands of data points — far beyond any VC transport budget.
- Real-time streaming (e.g., a live feed to an insurer's risk model during a test drive) is a continuous channel, not a point-in-time credential.
- Regulatory submissions (HOS logs, emissions data) may require structured VSS-format files in specific schemas that are too large to embed.

In these cases the VC acts as a **capability token and provenance anchor**: it asserts that the vehicle (identified by its DID) consents to sharing a defined set of VSS signals over a defined period, and it carries a cryptographic commitment (content hash or Merkle root) to the VSS data so that a verifier can confirm the data was not altered after the VC was issued.

**Structure:**

```
┌────────────────────────────────────────┐     ┌─────────────────────────────┐
│  VC (signed by vehicle DID)            │     │  VSS Data Payload           │
│  - vehicle identity claims             │     │  (VISS stream / file)       │
│  - consent scope (signal list,         │     │  - Vehicle.Speed[]          │
│    time window)                        │     │  - Vehicle.CurrentLocation[]│
│  - data hash / Merkle root  ──────────►│────►│  - Vehicle.Powertrain.*[]  │
│  - vssEndpoint URI                     │     │  - ...                      │
└────────────────────────────────────────┘     └─────────────────────────────┘
         VC delivered once                       Data streamed or batched
         (OpenID4VCI or VC issuance)             (COVESA VISS / HTTP / MQTT)
```

**When this is the right pattern:**

- **UBI telematics data collection (UC-9):** The insurer needs weeks of trip data. The UBI VC encodes the driver's consent (which signals, what time window, which aggregation policy) and a VISS endpoint URI. The telematics platform pulls the VSS stream from the vehicle using the VC as the authorization token. At renewal, a separate attestation VC encodes the aggregate summary statistics derived from that stream.

- **Fleet compliance reporting — HOS / IFTA (UC-15, UC-19):** The VC is the driver identity and consent assertion; the underlying ELD log (VSS-formatted trip segments, driver activity states — VSS has no duty-status signals today, so an ELD extension would be needed) is submitted as a structured file to FMCSA. The VC's hash commitment lets FMCSA verify the log file matches what the vehicle signed.

- **Emissions compliance (UC-19, fleet):** `Vehicle.Diagnostics.*`, `Vehicle.Powertrain.*` and OBD-overlay signals over a reporting period are submitted as a VSS data file. The VC asserts vehicle identity and calibration attestation; the emissions authority verifies the data file against the VC's hash.

- **Port and border pre-clearance (UC-20):** The cargo manifest VC references a VSS-encoded cargo sensor payload (load cell readings, refrigeration temperature via `Vehicle.Cargo.*` signals if defined in the VSS extension) as a separate attachment. Customs can verify both the manifest credential and the sensor data independently.

- **Live ADAS or safety data sharing (future):** A research institution or road safety authority requests live ADAS signal data from a fleet. The VC encodes consent and data access scope; the institution receives a VISS WebSocket stream authenticated by the VC. This pattern aligns with W3C VISS v2 / SSEP capability negotiation.

**Design constraints for dual-channel pattern:**

- **Hash commitment:** The VC must carry a cryptographic commitment to the VSS data (SHA-256 content hash of the data file, or Merkle root of a time-series batch) at issuance time. This requires the data to be finalized before the VC is signed — workable for historical data (trip logs, incident snapshots post-processing) but not for live streams; for streaming use cases, the VC scopes the consent and the stream is authenticated by the vehicle's DID separately.
- **VSS endpoint reference:** A `vssEndpoint` URI in the VC credentialSubject (analogous to the `fnolEndpoint` proposed for COVESA VVC in the FNOL report) points to the VISS server or data API where the VSS data can be retrieved. The verifier authenticates to this endpoint using the VC as the bearer credential.
- **COVESA VISS alignment:** W3C Vehicle Information Service Specification (VISS) v2 defines the REST/WebSocket API for accessing VSS signals from a vehicle server. The dual-channel pattern maps naturally onto VISS: the VC is the authorization artifact; VISS is the data delivery channel. A `vssEndpoint` claim pointing to a VISS server URI, combined with OpenID4VP for VC presentation as the auth step, would constitute a complete, standards-based vehicle data sharing protocol.

---

### VSS Integration Summary by Use Case

| UC | VSS Role | Pattern | Key VSS Signals |
|---|---|---|---|
| UC-6 (eFNOL) | Incident evidence — speed, location, airbag at moment of impact | Embedded in VC | `Vehicle.Speed`, `Vehicle.Acceleration.*`, `Vehicle.CurrentLocation.*`, `Vehicle.Cabin.Seat.Row1.DriverSide.Airbag.IsDeployed`, `Vehicle.Safety.Rollover` |
| UC-7 (Theft alert) | Location trajectory from detection to recovery | Embedded in VC (array of timestamped samples) | `Vehicle.CurrentLocation.*`, `Vehicle.Speed` |
| UC-8 (eCall bridge) | Same incident snapshot as UC-6, parallel insurer channel | Embedded in VC | Same as UC-6 |
| UC-9 (UBI) | Consent scope and aggregate stats in VC; raw trip data via separate feed | Dual-channel | `Vehicle.TraveledDistance`, `Vehicle.Speed` (aggregated), `Vehicle.Driver.AttentiveProbability` (if available) |
| UC-10 (Plug & Charge) | Charging session receipt — energy delivered, SoC delta | Embedded in VC | `Vehicle.Powertrain.TractionBattery.StateOfCharge.Current`, session timestamps |
| UC-15 (ELD / HOS) | Driver activity log submitted as VSS file; VC provides identity + hash commitment | Dual-channel | `Vehicle.TraveledDistance`, `Vehicle.CurrentLocation.*`, duty-status transitions (VSS ELD extension needed) |
| UC-19 (Fleet compliance) | Emissions and diagnostic data filed as VSS batch; VC is identity + calibration attestation | Dual-channel | `Vehicle.Diagnostics.DTCList`, `Vehicle.Powertrain.*` (OBD PIDs via the VSS OBD overlay) |
| UC-20 (Border pre-clearance) | Cargo sensor attestation attached to cargo manifest VC | Dual-channel | `Vehicle.Cargo.*` (VSS extension), refrigeration temp, load sensor readings |

---

### Gap: VSS Claim Vocabulary in COVESA VVC

Currently, COVESA VVC defines credential types for vehicle registration, vehicle title, vehicle insurance and proof of insurance (an incident/FNOL credential and `fnolEndpoint` are proposed in the FNOL report but not yet in the vocabulary), and does not register VSS signal paths as named claim types within the VVC vocabulary. Doing so would:

1. Allow verifiers to resolve the semantics of VSS claims in a VC without a custom context extension per deployment
2. Enable selective disclosure policies to be expressed in terms of named VSS claim groups (e.g., "location claims", "powertrain claims") rather than individual signal paths
3. Provide a shared namespace for the `vssEndpoint` URI scheme and the dual-channel data reference pattern

This is a concrete work item for COVESA VVC in coordination with the Commercial Vehicles WG and the AOSP wallet workstream.

---

## Use Cases

### Category 1: Government Identity & Vehicle Credentials

**UC-1: Roadside Credential Presentation**

A law enforcement officer or roadside inspector presents a QR code or NFC tap; the head unit wallet presents the vehicle registration credential and the driver's mDL via ISO 18013-5 / OpenID4VP. Selective disclosure limits the presentation to legally required fields.

*Standards:* ISO 18013-5, OpenID4VP 1.0, COVESA VVC (registration), W3C VC selective disclosure.  
*Wallet layer:* Proximity presentment (BLE/NFC from head unit); Multipaz proximity presentment APIs.

*Exchange model:* **Direct A1 (stationary), Direct A2 (C-V2X V2V moving), and Cloud-to-Client MDT (B).**

The proximity flow — officer holds a BLE/NFC reader to the vehicle — is the baseline. It requires no network, provides strong privacy, and is driver-visible. The MDT (Mobile Data Terminal) alternative is increasingly relevant: the officer's ruggedized in-cruiser computer, connected to CJIS/NCIC and the state DMV over secure cellular, sends an OpenID4VP presentation request to the vehicle's registered network endpoint. The vehicle responds with a signed VP; the MDT verifies it locally and can forward to NCIC for outstanding warrant or suspended-license checks simultaneously. The MDT model eliminates the need for the officer to carry a proximity reader, and allows credential verification before the officer exits the cruiser. The tradeoff is that it requires network connectivity and a registered vehicle endpoint — and raises procedural questions in jurisdictions where credential presentation must be driver-visible and consensual.

A third path is emerging via **C-V2X sidelink (Model A2, V2V)**: a police vehicle equipped with an NR-V2X PC5 terminal initiates a unicast sidelink session with the target vehicle's C-V2X modem while both are in motion. The VC wallet on the target vehicle's head unit responds with a signed selective-disclosure VP (registration, insurance, license status) transmitted over the 5.9 GHz sidelink. This enables credential exchange without either vehicle stopping — while pacing alongside at highway speed, within the ~200 m sidelink range. The VP is then forwarded from the officer's V2X terminal to the MDT for NCIC/CJIS cross-reference. This approach depends on the target vehicle having an NR-V2X-capable modem in addition to the AOSP head unit, and on a profile of OpenID4VP adapted for PC5 unicast transport rather than HTTP — neither of which is standardized yet.

---

**UC-2: Cross-Jurisdiction Credential Presentation**

A vehicle traveling across state or national borders presents jurisdiction-specific credentials from the head unit wallet to the appropriate verifier. The wallet resolves which credential format the verifier requires (mdoc vs. W3C VC) and presents accordingly.

*Standards:* ISO 18013-5, W3C VC v2.0, OpenID4VP 1.0, COVESA VVC.

*Exchange model:* **Direct A1 (at fixed readers), Cloud-to-Cloud (C, advance declaration), and Direct A2 (C-V2X, lane approach).**

At fixed border or weigh station readers, proximity exchange via ISO 18013-5 BLE/NFC is the natural mode — the vehicle stops, the reader is fixed infrastructure. Cloud-to-cloud advance declaration is a complementary mode: a fleet telematics platform submits a credential bundle to the relevant customs authority (CBP ACE in the US, customs EDI systems in the EU) hours before the vehicle arrives, enabling pre-clearance decisions without any at-the-booth exchange. C-V2X sidelink adds a third path: RSUs deployed at the approach lane initiate a PC5 unicast session with the vehicle 200–500 m before the booth, exchange the credential bundle at approach speed, and deliver a pre-verification result to the officer's terminal before the vehicle arrives. This is the use case where V2X delivers the clearest operational value over BLE/NFC: the vehicle need not stop for the credential exchange, and the approach-lane RSU investment serves both credential verification and traffic safety messaging (SPaT, work zone warnings) on shared infrastructure.

---

**UC-3: Digital Vehicle Title Transfer**

When a vehicle is sold, the title VC is cryptographically revoked by the issuing DMV and a new credential issued to the new owner via the Bitstring Status List revocation mechanism. Eliminates paper title delays.

*Standards:* W3C VC v2.0, Bitstring Status List v1.0, COVESA VVC (title), W3C DIDs.

*Exchange model:* **Cloud-to-Client (issuance) and Cloud-to-Cloud (registry).**

The seller's title VC revocation and the buyer's new credential issuance are both cloud-initiated events. The new owner's head unit receives the title VC via OpenID4VCI from the DMV issuer backend. Registry cross-checks between DMV, lienholder, and insurance systems are cloud-to-cloud. There is no meaningful proximity component — title transfer is a background administrative event, not a real-time presentation.

---

**UC-4: Vehicle Assignment Credential**

A fleet operator issues a time-scoped vehicle assignment credential to an authorized driver. The head unit wallet verifies the credential at ignition. Revocation propagates in near-real-time when the assignment expires.

*Standards:* W3C VC v2.0, DID-based issuance, Bitstring Status List, OpenID4VP 1.0.

*Exchange model:* **Cloud-to-Client (issuance).**

The fleet management system delivers the assignment credential to the head unit via OpenID4VCI. Verification at ignition is local — the head unit checks the credential's signature and revocation status without a network round-trip, which is important for vehicles in areas with poor connectivity. This is a pure cloud-to-client issuance use case; the presentation (at ignition) is device-local, not a network exchange.

---

### Category 2: Insurance — First Notice of Loss (FNOL)

**UC-5: Proof of Insurance (POI) Credential**

The insurer issues a POI VC to the vehicle's head unit wallet containing: policy number, coverage type, validity period, insurer DID, and a `fnolEndpoint` URI. The driver presents the POI VC on demand via selective disclosure.

*Standards:* W3C VC v2.0, COVESA VVC (`ProofOfInsuranceCredential`, released), OpenID4VP 1.0, W3C DIDs.  
*Gap:* `fnolEndpoint` property proposed in the FNOL report; not yet in VVC.

*Exchange model:* **Cloud-to-Client (issuance) and Cloud-to-Cloud (DMV verification at registration renewal).**

The insurer pushes the POI VC to the head unit at policy inception and renewal via OpenID4VCI — a cloud-to-client issuance. At a traffic stop the driver presents it via proximity. The DMV can verify insurance status at registration renewal by querying the insurer's backend directly (cloud-to-cloud), cross-referencing the VC credential ID against the issuer's registry without requiring the driver to present the credential at a DMV office. Both the issuance and the DMV-side verification benefit significantly from the cloud model; the proximity presentation at roadside is the fallback.

---

**UC-6: Automated eFNOL Submission**

On a triggering event (collision detection via airbag deployment, G-force threshold, or geofence breach), the head unit wallet generates and signs an incident VC (GPS coordinates, speed/heading, VSS-encoded sensor readings, timestamp, vehicle DID) and delivers it to the `fnolEndpoint` in the POI credential. A co-signature from an attached telematics device attests sensor calibration and data integrity. FNOL lag reduced from days to minutes.

*Standards:* W3C VC v2.0, COVESA VSS, proposed COVESA VVC incident/FNOL credential (see FNOL report), W3C DIDs, OpenID4VP 1.0.  
*Reference:* [COVESA FNOL VC Standards Report](https://github.com/COVESA/commercial-vehicles/blob/main/reports/connected-vehicle-fnol-vc-standards.md)  
*VSS:* **Embedded (Pattern 1).** `Vehicle.Speed`, `Vehicle.Acceleration.Longitudinal`, `Vehicle.CurrentLocation.*`, `Vehicle.Cabin.Seat.Row1.DriverSide.Airbag.IsDeployed`, `Vehicle.Safety.Rollover`, `Vehicle.Chassis.Accelerator.PedalPosition` — signed as VC claims at the moment of impact.

*Exchange model:* **Cloud-to-Cloud (primary).**

The head unit autonomously submits the signed incident VC to the insurer's `fnolEndpoint` over HTTPS. There is no human or proximity reader involved — the vehicle is acting as an autonomous agent. Once in the insurer's system, the VC becomes a cloud artifact that can be exchanged with reinsurers, repair networks, road safety authorities, and legal systems entirely in the cloud. This is the use case most clearly served by cloud-to-cloud: the vehicle generates the credential, but everything that follows is machine-to-machine. Proximity exchange is not applicable — there is no verifier physically present at the moment of collision.

---

**UC-7: Theft Alert VC**

On detection of unauthorized vehicle movement, the head unit wallet generates a signed theft VC with location trajectory. The wallet routes a verifiable presentation to the insurer endpoint and optionally to a law enforcement endpoint. Vehicle DID provides a cryptographic chain of custody persistent even if the head unit is later tampered with (key material in TEE/StrongBox).

*Standards:* W3C VC v2.0, OpenID4VP 1.0, W3C DIDs, proposed COVESA VVC theft incident credential (S2DM `VehicleTheftIncident` model exists in the Commercial Vehicles WG).  
*VSS:* **Embedded (Pattern 1).** Time-series array of `Vehicle.CurrentLocation.*` and `Vehicle.Speed` samples from detection event onward; small enough to embed directly as a VC claim array.

*Exchange model:* **Cloud-to-Cloud (primary).**

The vehicle submits the theft VC to the insurer and law enforcement endpoints autonomously, with no occupant present. From those cloud endpoints, the credential can be forwarded to law enforcement dispatch systems, recovery networks, and insurance investigators — all cloud-to-cloud. The TEE-backed vehicle DID ensures the credential's provenance is verifiable even if the physical device is later recovered tampered.

---

**UC-8: eCall Bridge**

EU eCall notifies emergency services; a parallel VC-signed channel notifies the insurer simultaneously. The head unit wallet holds both the emergency contact credential and the POI VC and fires both channels on the same trigger event.

*Standards:* EU eCall (112; EN 15722 MSD), W3C VC v2.0, COVESA VVC (POI; incident credential proposed).  
*VSS:* **Embedded (Pattern 1).** Same snapshot as UC-6 — the parallel insurer VC carries the same VSS signal claims as the FNOL credential, signed by the vehicle DID at the moment the eCall trigger fires.

*Exchange model:* **Cloud-to-Cloud (primary).**

eCall's existing D2D (device-to-PSAP) channel handles the emergency services notification via the standardized eCall protocol. The parallel VC submission to the insurer is a separate cloud push from the vehicle. Both are autonomous vehicle-initiated actions with no driver interaction. Once received by the insurer, further exchanges with reinsurers or road safety bodies are cloud-to-cloud.

---

**UC-9: Usage-Based Insurance (UBI) Credential**

The insurer issues a UBI policy credential held in the head unit wallet with embedded telematics consent terms. At renewal, the driver presents a selective disclosure proof (aggregate miles, risk band) without exposing raw trip data. Consent and data minimization are enforced at the VC layer.

*Standards:* W3C VC v2.0, SD-JWT VC, COVESA VSS (odometer, driving behavior), OpenID4VP 1.0.  
*VSS:* **Dual-channel (Pattern 2).** The UBI policy VC encodes consent scope (which signals, which time window) and a `vssEndpoint` URI. Raw trip data — `Vehicle.TraveledDistance`, `Vehicle.Speed` samples, hard-braking events — streams via COVESA VISS to the telematics platform. At renewal, a separate SD-JWT attestation VC embeds aggregate statistics (`Vehicle.TraveledDistance` total, risk-band score) as selectively-disclosable claims so the driver can prove aggregate behavior without exposing raw trip data.

*Exchange model:* **Cloud-to-Client (issuance and renewal), Cloud-to-Cloud (telematics aggregation).**

Issuance is cloud-to-client: the insurer delivers the UBI credential to the head unit wallet via OpenID4VCI. Telematics data aggregation — the underlying data that informs the risk score — is cloud-to-cloud between the telematics platform and the insurer. At renewal, the driver can present a selective disclosure VP either by proximity (e.g., on an insurer's web portal via OpenID4VP browser flow), or the insurer's backend can request the VP from the vehicle's registered endpoint (cloud-to-client pull). The cloud model for renewal is preferable because it does not require the driver to visit an office or interact with a kiosk; the insurer queries the vehicle directly.

---

### Category 3: In-Vehicle Payments

**UC-10: ISO 15118 Plug & Charge with VC Identity Binding**

The head unit wallet holds an EV contract credential. The vehicle authenticates to the charging station via ISO 15118-20, with the contract credential linking payment authorization to a verifiable vehicle identity (DMV-issued). Fleet billing splits charging costs to the correct cost center automatically. ISO 15118 is a vehicle-to-charger protocol — head unit is the only viable holder.

*Standards:* ISO 15118-20 (required for new/renovated EU charging points from 1 Jan 2027 under Delegated Regulation (EU) 2025/656), W3C VC v2.0, COVESA VVC (vehicle registration; an EV contract credential would be a new type).  
*Alignment:* COVESA In-Car Wallet project.  
*VSS:* **Embedded (Pattern 1) for fleet billing.** `Vehicle.Powertrain.TractionBattery.StateOfCharge.Current` (start and end), energy delivered, and session timestamps embedded in the charging session VC — creating a verifiable receipt bound to the vehicle DID for fleet cost allocation and tax credit documentation.

*Exchange model:* **Direct A1 (at the charger, primary) and Cloud-to-Client (contract provisioning).**

The ISO 15118-20 protocol is inherently proximity-based: the vehicle connects to the charger physically, and the certificate and contract credentials are exchanged over the power line communication (PLC) channel or vehicle-to-grid (V2G) network — no cellular required at exchange time. This makes Plug & Charge one of the few use cases where proximity is mandated by the underlying protocol rather than chosen for convenience. Cloud-to-client applies to the upstream provisioning: the e-mobility service provider (eMSP) delivers the contract certificate to the vehicle's head unit via OpenID4VCI before the charging session begins.

---

**UC-11: Toll Payment with Vehicle Identity Binding**

The head unit wallet presents a payment credential bound to a vehicle identity credential for toll processing. Identity binding enables fleet accounts, dispute resolution, and tax documentation. Verification at highway speed.

*Standards:* W3C VC v2.0, ISO 18013-5, OpenID4VP 1.0, COVESA VVC (vehicle identity).  
*Industry precedent:* North Carolina Turnpike Authority / Volvo Car USA / Mastercard in-car toll payment pilot (announced Sept 2025).

*Exchange model:* **Direct A1 (DSRC), Direct A2 (C-V2X gantry), Cloud-to-Client (B, cellular-assisted), and Cloud-to-Cloud (C, fleet reconciliation).**

Toll is a four-layer use case. The at-speed transaction itself is proximity-like (DSRC at 5.9 GHz, which does not use ISO 18013-5 but is structurally a device-to-reader exchange at the gantry). Cellular-assisted tolling — where the vehicle's head unit presents a VP to the toll authority's backend via a cellular connection — is cloud-to-client and trades sub-100ms latency for the ability to handle complex credential logic (fleet accounts, tax exemptions) that DSRC's narrow window cannot support. Fleet account reconciliation — the toll authority submitting a signed trip VC to the fleet operator's billing system — is cloud-to-cloud. NR-V2X sidelink at 5.9 GHz is the natural evolution path for gantry tolling: rather than DSRC (WAVE, IEEE 802.11p), a C-V2X RSU at the gantry can initiate a PC5 unicast session with the approaching vehicle and receive a signed, fleet-identity-bound VC directly — providing richer payment authorization data than a transponder beep, at comparable sub-100ms latency, within the existing 5.9 GHz band allocation.

---

**UC-12: Parking with Verified Vehicle Identity**

The head unit wallet presents a fleet payment credential plus vehicle identity credential at a connected parking facility. Enables permit validation, automated expense allocation, and ticketless exit.

*Standards:* W3C VC v2.0, OpenID4VP 1.0, COVESA VVC (vehicle identity).

*Exchange model:* **Direct A1 (gate reader) and Cloud-to-Client (permit validation).**

At the entry gate, proximity exchange via QR or NFC is the natural mode — fast, reliable, works in underground garages with poor cellular. Permit validation (confirming the vehicle is on an approved corporate list) can be a cloud-to-client call from the parking management system to the fleet's credential registry, without requiring the driver to present anything explicitly.

---

**UC-13: Fuel and Proximity Retail**

Geolocation triggers payment credential presentation at a fueling station. Fleet fuel credentials as VCs enforce spend controls at the credential level, enabling richer policy without per-merchant backend integrations.

*Standards:* W3C VC v2.0, OpenID4VP 1.0, COVESA VVC (fleet credential).

*Exchange model:* **Direct A1 (at the pump) and Cloud-to-Client (merchant POS verification).**

The fuel station's point-of-sale system can act as either a proximity reader (NFC/QR at the pump) or a cloud-to-client verifier that requests a VP from the vehicle's registered endpoint when the vehicle's presence is detected geofencing-style. The cloud-to-client model enables richer fleet policy enforcement — the merchant's backend can query the fleet's fuel credit limit in real time — but requires connectivity. The proximity model is simpler and faster for most retail scenarios.

---

### Category 4: Driver Identity & Access

**UC-14: mDL-Based Driver Authentication**

Driver's mDL (stored in head unit wallet, or relayed from phone via BLE/NFC alongside a CCC Digital Key session) authenticates at ignition. Cryptographic verification replaces PIN entry; the head unit logs a verifiable driver identity record.

*Standards:* ISO 18013-5, CCC Digital Key (Release 4.x), W3C DIDs, OpenID4VP 1.0.

*Exchange model:* **Direct A1 (primary), with Cloud-to-Client for revocation.**

Driver authentication at ignition is a local proximity exchange: the mDL credential (from phone via BLE, or from head unit wallet) is presented to the head unit's verifier component, which checks the signature locally. Revocation checking — confirming the driver's license has not been suspended since the credential was issued — requires a network fetch of the Bitstring Status List from the DMV's endpoint. In connectivity-constrained environments, cached revocation data with a defined staleness window is acceptable. The cloud model is not appropriate for ignition authorization itself — introducing a network dependency on starting the vehicle creates an unacceptable failure mode.

---

**UC-15: ELD / HOS Driver Identity**

FMCSA ELD mandate requires verified driver identity for Hours of Service logs. A VC-based driver credential presented to the head unit replaces manual driver ID entry, binds the HOS log to a cryptographically verified identity.

*Standards:* ISO 18013-5, W3C VC v2.0, FMCSA ELD mandate (49 CFR Part 395).  
*VSS:* **Dual-channel (Pattern 2).** The driver identity VC carries the cryptographic identity binding; the HOS log itself — trip segments, duty-status state transitions (an ELD extension to VSS would be needed; the `Vehicle.Driver` branch covers attention and fatigue, not duty status), odometer readings from `Vehicle.TraveledDistance` — is submitted as a structured VSS-formatted file with the VC providing a hash commitment and identity attestation.

*Exchange model:* **Cloud-to-Cloud (HOS submission to FMCSA).**

The driver identity binding at the ELD is local (proximity or device-local verification). The significant exchange is the submission of the HOS log — now carrying a VC-signed driver identity — from the fleet's telematics platform to FMCSA's systems. This is a cloud-to-cloud workflow: the fleet backend packages the signed HOS records as a verifiable presentation and submits them to FMCSA's Electronic Logging Device portal. The cryptographic driver identity binding in the VC replaces the current reliance on self-reported driver ID, which is a known audit weakness.

---

**UC-16: Cross-Fleet Driver Credential**

In rental, rideshare, or multi-operator fleet scenarios, a driver presents a universal credential (DID + mDL + operator endorsements) to the head unit wallet. Any compatible vehicle verifies the credential without carrier-specific application installation.

*Standards:* W3C VC v2.0, ISO 18013-5, W3C DIDs, OpenID4VP 1.0.

*Exchange model:* **Cloud-to-Client (issuance of operator endorsement VC) and Direct A1 (presentation to vehicle).**

The operator endorsement credential — authorizing the driver to operate a specific class or fleet of vehicles — is issued cloud-to-client by the fleet operator's management system. The driver carries it in their phone wallet or the head unit. Presentation at ignition is proximity: the driver's device presents the credential to the vehicle's head unit verifier locally. The cross-fleet model requires a shared credential schema (COVESA VVC driver endorsement type) so that Vehicle A and Vehicle B, operated by different fleet companies, can both verify the same credential without a common backend.

---

**UC-17: Cargo Endorsement Verification**

Transporting regulated cargo (alcohol, pharmaceuticals, hazardous materials) requires verified driver endorsements. The head unit wallet presents the relevant credential at cargo pickup, creating a verifiable chain of custody before the vehicle leaves the terminal.

*Standards:* ISO 18013-5, W3C VC v2.0, OpenID4VP 1.0, COVESA VVC (driver endorsement).

*Exchange model:* **Direct A1 (terminal gate reader), Cloud-to-Client (B, logistics platform API), and Direct A2 (C-V2X, port gate lane).**

At a physical terminal gate, proximity exchange via QR or NFC is the primary mode — the gate reader verifies the driver's endorsement credential before raising the barrier. The logistics platform can also verify endorsements via a cloud-to-client request to the driver's registered endpoint as part of electronic dispatch, before the driver physically arrives — confirming endorsement validity at load assignment rather than at gate, which prevents a wasted trip if a license has lapsed. At high-throughput port and intermodal terminal gates (Long Beach, Rotterdam), C-V2X RSUs mounted at the gate lane can authenticate both the vehicle credentials and the driver's cargo endorsements via PC5 sidelink groupcast as the truck approaches the weigh-in station at low speed — allowing the gate control system to pre-stage a lane assignment before the truck reaches the barrier, reducing dwell time in congested gate queues.

---

### Category 5: Regulatory & Compliance

**UC-18: eIDAS 2.0 / EUDIW In-Vehicle Compliance**

EU member states must offer at least one EUDI Wallet by 24 December 2026; relying-party acceptance obligations for regulated sectors phase in after that date (check Art. 5f of Regulation (EU) 2024/1183). An AOSP head unit wallet implementing the EUDIW attestation interface could present PID, mDL and, where attestation types are defined, insurance and vehicle registration credentials across EU jurisdictions. There is no general in-vehicle presentation requirement in the Regulation, so the use case is an opportunity rather than a compliance obligation.

*Standards:* eIDAS 2.0, EUDIW attestation format, W3C VC v2.0, ISO 18013-5.  
*Wallet layer:* EUDI Android library set.

*Exchange model:* **All three models apply (A1, B, and C).**

EUDIW credential issuance from member state providers is cloud-to-client (OpenID4VCI). In-vehicle presentation to law enforcement, border agents, or insurance verifiers is proximity. Regulatory reporting — the member state demonstrating wallet deployment and usage statistics to the European Commission — is cloud-to-cloud. This use case sits at the intersection of all three models and is the strongest argument for the COVESA AOSP wallet supporting all three exchange paths rather than optimizing for one.

---

**UC-19: Fleet Compliance Credential Bundle**

A single verifiable presentation from the head unit containing: USDOT number VC, vehicle inspection VC, emissions compliance VC, IFTA tax credential, driver qualification file VC. Revocation status checked at presentation time. Presented to shipper at dispatch or enforcement at roadside.

*Standards:* W3C VC v2.0, Bitstring Status List, OpenID4VP 1.0, COVESA VVC (compliance bundle), FMCSA/DOT data schemas.  
*VSS:* **Dual-channel (Pattern 2) for emissions and diagnostics.** The compliance bundle VC asserts vehicle identity, inspection status, and regulatory credentials. A separate VSS batch file of `Vehicle.Diagnostics.*`, `Vehicle.Powertrain.*` and OBD-overlay readings over the reporting period is submitted alongside the VC for emissions compliance verification, with the VC carrying a hash commitment to the data file.

*Exchange model:* **Direct A1 (roadside weigh station, stationary), Cloud-to-Cloud (C, pre-dispatch shipper), and Direct A2 (C-V2X, weigh station approach).**

At a roadside weigh station, the enforcement officer's fixed reader requests the compliance bundle via proximity exchange (vehicle stops). Pre-dispatch, the fleet operator's backend submits the same bundle to the shipper's compliance system via cloud-to-cloud — confirming the truck is legal to load before the driver arrives at the terminal. The pre-dispatch cloud-to-cloud flow is arguably higher value: catching a lapsed IFTA credential or an overdue inspection before the truck is loaded prevents a wasted trip and potential enforcement action. C-V2X sidelink extends the roadside weigh station scenario: RSUs in the weigh-station approach corridor can initiate a PC5 unicast session with the truck at highway speed, receive the compliance bundle VC, and transmit a bypass/pull-in decision to the vehicle's head unit before the driver reaches the bypass loop — mirroring what PrePass transponders do today but with cryptographically verifiable credential content rather than a simple binary signal.

---

**UC-20: Commercial Vehicle Border Pre-Clearance**

A commercial vehicle approaching a border crossing presents a credential bundle (vehicle registration, cargo manifest VC, driver identity, customs bond, hazmat declaration) from the head unit wallet via ISO 18013-5 / OpenID4VP. Pre-clearance decisions are made before the vehicle reaches the booth.

*Standards:* ISO 18013-5, W3C VC v2.0, OpenID4VP 1.0, COVESA VVC (cargo manifest, vehicle, driver credentials), WCO data model alignment.  
*VSS:* **Dual-channel (Pattern 2) for cargo sensor data.** The cargo manifest VC references a VSS-encoded cargo sensor payload — refrigeration temperature, load cell readings, hazmat container seal status via `Vehicle.Cargo.*` signals (VSS extension required) — as a separate attachment. Customs can verify the manifest credential and the sensor data independently; the VC's hash commitment links the two.

*Exchange model:* **Cloud-to-Cloud (C, advance declaration, primary), Direct A2 (C-V2X, lane approach), and Direct A1 (at the booth, final check).**

The advance declaration — submitting the credential bundle to CBP's Automated Commercial Environment (ACE) or EU customs EDI systems hours before arrival — is cloud-to-cloud and is where the pre-clearance decision is actually made. For CTPAT-certified carriers, this alone may eliminate the at-booth stop entirely. C-V2X sidelink provides the final real-time verification layer: RSUs in the border approach lane initiate a PC5 unicast session with the truck at approach speed, re-verify the credential bundle against the pre-declared bundle (checking for revocations that occurred since the advance submission), and deliver a lane-assignment signal to the vehicle — green/bypass or red/pull aside — before the booth. This eliminates the risk that a credential revoked between the advance submission and physical arrival goes undetected. The at-booth proximity exchange is the fallback for non-pre-cleared vehicles or systems without V2X infrastructure.

---

## Recommendation to the COVESA AOSP App Framework Group

### The Gap in the Current Scope

The COVESA AOSP SDK currently standardizes: UnifiedPush Notifications, Entertainment Stream, Emulator, Vehicle Data, and the shared SDK library framework. It does not include a credential management or digital wallet layer.

The COVESA In-Car Wallet project addresses payment orchestration (toll, parking, EV charging, fuel) but not the underlying VC credential management infrastructure those payment flows depend on for identity binding, fleet account authorization, and regulatory compliance presentation.

The COVESA Vehicle Credentials Vocabulary defines credential schemas but has no reference implementation that runs on a GAS-free AOSP head unit.

This creates a concrete gap: OEMs and fleet operators building on non-GAS AOSP have no standardized, open-source path to implement W3C VC / ISO 18013-5 credential management on the head unit.

### Proposed: COVESA AOSP Digital Wallet Workstream

#### Phase 1 (Fast Path): Head-Unit Verifier Library

The fastest deliverable — and the one most likely to get immediate adoption — is a **GAS-free verifier library** for AOSP head units. This does not require building a wallet. It requires a credential verification component that:
- Validates W3C VC / SD-JWT / mdoc presentations received over BLE/NFC or HTTPS
- Checks revocation via W3C Bitstring Status List (cached for offline)
- Resolves DIDs from a trust registry (COVESA VVC, AAMVA, CA DMV)
- Operates without Google Play Services

This immediately enables: mDL-based driver authentication at ignition (phone holds, vehicle verifies), fleet driver access control, and law enforcement roadside verification — all using existing phone wallets. No new OEM wallet infrastructure is required.

#### Phase 2: Head-Unit Holder for Vehicle-Subject Credentials

Once the verifier layer is proven, add a holder library for the narrow set of use cases that genuinely require vehicle-side credential holding:

**Scope:** Design, specify, and contribute a wallet library module to the COVESA AOSP SDK that enables:
- Credential storage with hardware-backed key management (Android StrongBox / TEE, no GAS dependency)
- Credential issuance via OpenID4VCI and/or the W3C VC API (cloud-to-client)
- Credential presentation via OpenID4VP and ISO 18013-5 proximity presentment (BLE/NFC)
- Cloud-to-cloud VC submission via the `fnolEndpoint` and equivalent autonomous push patterns
- COVESA VVC credential type support (vehicle registration, POI, FNOL, fleet compliance)
- Revocation checking via W3C Bitstring Status List

**Recommended foundation:** OWF Multipaz (Kotlin Multiplatform, Apache 2.0, Android Keystore native, ISO 18013-5/7 + OpenID4VP). Contribute COVESA VVC credential type definitions upstream to OWF Multipaz.

**Coordination:**
- With COVESA In-Car Wallet: VC credential management is the identity/authorization layer; In-Car Wallet provides the payment orchestration layer above it
- With COVESA VVC: wallet implements the credential types VVC defines; AOSP group should have a seat in VVC discussions
- With OWF: formal collaboration on Multipaz to avoid divergent forks

### Specific Work Items

| Item | Action | Coordination |
|---|---|---|
| COVESA AOSP wallet workstream | Propose charter to AOSP App Framework chairs (FORVIA, BMW, GM) | COVESA AOSP group |
| COVESA SDK wallet library | Integrate OWF Multipaz as a COVESA library | OWF + COVESA joint contribution |
| GAS-free AOSP wallet architecture guidance | Document design constraints and tested configuration | COVESA AOSP group |
| COVESA VVC credential types in Multipaz | Contribute VVC credential type definitions to OWF Multipaz | COVESA VVC + OWF |
| In-Car Wallet integration spec | Define the interface between VC wallet layer and payment orchestration | COVESA In-Car Wallet project |
| EUDIW attestation mapping | Map VVC types to EUDIW attestation rules (Dec 2026 wallet deadline) | COVESA / eIDAS alignment |
| Telematics device attestation VC | Define co-signer credential type in VVC for attached telematics hardware | COVESA VVC |
| Vehicle network endpoint spec | Define a standardized DID service endpoint for cloud-to-client VP requests | COVESA VVC + IETF |
| V2X VC application-layer profile | Define VC URI and compact VC payload types for NR-V2X application messages; profile OpenID4VP for PC5 unicast transport | COVESA + 5GAA + 3GPP SA6 |
| SCMS–VC trust federation spec | Define how V2X SCMS trust anchors vouch for VC issuer public keys so RSUs can verify both layers without separate trust configuration | 5GAA + COVESA VVC |

---

## Relationship to Other COVESA and External Work

| Group / Project | Relationship to a COVESA AOSP Wallet Workstream |
|---|---|
| **COVESA VVC** | Defines the credential schemas the wallet would implement. CA DMV production deployment (registration + POI) is the immediate driver. The wallet workstream should have representation in VVC discussions. |
| **COVESA In-Car Wallet** | Handles payment orchestration above the VC layer. A wallet workstream provides the identity and credential management infrastructure In-Car Wallet's payment use cases (ISO 15118, toll, parking) depend on. These are complementary, not competing. |
| **COVESA Commercial Vehicles WG** | Source of fleet-specific credential types (compliance bundle, cargo manifest, driver qualification) that the wallet workstream would need to support. |
| **COVESA FNOL Report** | Technical architecture for insurance/FNOL use cases (UC-5 through UC-9); a wallet workstream would produce the implementation layer for that work. |
| **OWF (OpenWallet Foundation)** | Home of Multipaz (recommended wallet library foundation). A formal COVESA–OWF collaboration would allow COVESA VVC credential types to be contributed upstream to Multipaz rather than maintained as a private fork. |
| **W3C VC WG** | VCDM v2.0 and the associated Recommendations (Data Integrity, EdDSA/ECDSA cryptosuites, JOSE/COSE, Bitstring Status List, Controlled Identifiers; 15 May 2025) are the normative foundation. In-progress work relevant here: Recognized Entities, VC Barcodes, Forgery Defense and Quantum-Resistant Cryptosuites (see the [completeness analysis](w3c-verifiable-credentials-completeness-analysis.md#13-in-progress-stated-openly)). These use cases may inform the next W3C VC charter cycle's automotive/IoT work items. |
| **W3C CCG / VC API / VCALM** | The W3C VC API (CCG Community Report) is an HTTP-based issuer and verifier interface; CA DMV's OpenCred verifier supports it alongside OpenID4VP. VCALM (VC WG Working Draft) complements it. An AOSP wallet workstream should evaluate VC API alongside OpenID4VCI/4VP for COVESA VVC integration, given CA DMV's active deployment. |
| **OpenID Foundation** | OpenID4VP 1.0 (Final, July 2025) and OpenID4VCI 1.0 (Final, Sept 2025) are the presentation and issuance protocols; ISO/IEC TS 18013-7:2025 binds OpenID4VP to the Digital Credentials API. Wallet workstream should track OpenID4VP profile work for automotive. |
| **W3C Digital Credentials API / Android Credential Manager** | The browser and OS API through which verifiers reach wallets (W3C Working Draft, shipping in Chrome; Android implements it in Credential Manager with SD-JWT VC and mdoc). A non-GAS head unit has no equivalent, which is part of the case for a COVESA-provided layer. |
| **OpenWallet Foundation / LF Decentralized Trust** | OWF is moving into LFDT effective 1 January 2027; Multipaz, Credo, ACA-Py and the Aries-lineage projects are stated to keep their governance and charters. Re-check project homes before citing them. |
| **eIDAS 2.0 / EC** | EU member states must provide a wallet by 24 December 2026. COVESA AOSP wallet must support EUDIW attestation formats for EU-market vehicles; EUDI library set is the recommended dependency for this slice. |
| **5GAA / C-V2X ecosystem** | C-V2X sidelink (Model A2) extends the Direct exchange model to highway-speed and extended-range scenarios: law enforcement V2V stops, border/port approach lanes, weigh station bypass, and toll gantries. A COVESA AOSP wallet workstream should coordinate with 5GAA on: (a) a VC URI or compact VC payload definition for V2X application messages; (b) a profile of OpenID4VP for PC5 unicast transport; (c) SCMS–to–VC-issuer trust federation. The V2X credential exchange gap is currently unaddressed by any active standards body. |
| **3GPP SA6 / SA3** | 3GPP SA6 (application layer) and SA3 (security) cover NR-V2X application-layer security and ProSe (proximity services). A VC payload extension to the NR-V2X application layer would require SA6 engagement. |
| **ETSI TC ITS** | European ITS standardization body (EN 302 636 series, ETSI C-ITS security). EU-deployed RSUs follow ETSI security norms; any European V2X VC exchange profile must align with ETSI C-ITS certificate policy, not only IEEE 1609.2. |

---

## Related reports in this repository

- [W3C Verifiable Credentials completeness analysis](w3c-verifiable-credentials-completeness-analysis.md): status of the VC 2.0 family, in-progress specifications and open-source implementations
- [Open-source wallets for AOSP](aosp-open-source-wallets-comparison.md): comparison of phone-oriented wallet projects
- [Vehicle Verifiable Credentials explainer](vehicle-verifiable-credentials-explainer.md)
- [Connected vehicle FNOL and VC standards](connected-vehicle-fnol-vc-standards.md)
- [Vehicle inspection credential data requirements](vehicle-inspection-credential-data-requirements.md)
- [VC automotive insurance business case](vc-automotive-insurance-business-case.md)
- [OEM VVC adoption business case](oem-vvc-adoption-business-case.md)
- [Why motor vehicle agencies should adopt VVC](dmv-vvc-adoption-business-case.md)
- [Digital driver's licence global status](vc-driver-license-global-status-2025.md)

---

## Sources

- [COVESA In-Car Wallet – Payments & Orchestration](https://covesa.global/project/in-car-wallet-payments-orchestration/)
- [COVESA AOSP App Framework Standardization Group](https://covesa.global/project/aosp-app-framework-standardization-group/)
- [COVESA IVP as a Wallet proposed project](https://covesa.atlassian.net/wiki/spaces/WIK4/pages/39067223/IVP+as+a+Wallet+Proposed+Project)
- [W3C VC API (CCG Community Report)](https://w3c-ccg.github.io/vc-api/)
- [OWF Multipaz](https://github.com/openwallet-foundation/multipaz)
- [Google Security Blog: Android StrongBox and open standards for digital credentials (Sept 2026)](https://blog.google/security/android-strongbox-and-open-standards-digital-credentials/)
- [COVESA Vehicle Credentials Vocabulary](https://github.com/COVESA/vehicle-credentials-vocabulary)
- [COVESA VSS 6.1 (CHANGELOG: OBD branch removal, Safety branch)](https://github.com/COVESA/vehicle_signal_specification)
- [Bifold Wallet](https://github.com/digital-credential-frameworks/bifold-wallet)
- [EUDI Android Wallet UI](https://github.com/eu-digital-identity-wallet/eudi-app-android-wallet-ui)
- [EUDI Android Wallet Core library](https://github.com/eu-digital-identity-wallet/eudi-lib-android-wallet-core)
- [Procivis One Core](https://github.com/procivis/one-core) and [One Wallet](https://github.com/procivis/one-wallet)
- [SpruceKit Mobile](https://github.com/spruceid/sprucekit-mobile)
- [SpruceID: California DMV mobile driver's license](https://spruceid.com/success-stories/california-dmv-mobile-driver-license)
- [CA DMV OpenCred verifier](https://github.com/stateofca/opencred)
- [CA DMV Wallet](https://www.dmv.ca.gov/portal/ca-dmv-wallet/)
- [CA DMV Vehicle Credentials](https://www.dmv.ca.gov/portal/ca-dmv-wallet/vehicles/)
- [NIST: From DMV to Wallet](https://www.nist.gov/blogs/cybersecurity-insights/dmv-wallet-understanding-verifiable-digital-credential-issuance)
- [COVESA FNOL VC Standards Report](https://github.com/COVESA/commercial-vehicles/blob/main/reports/connected-vehicle-fnol-vc-standards.md)
- [COVESA CV Workshop: Connected Vehicle Safety & Mobility Data — Industry Workshop (July 2026)](https://docs.google.com/presentation/d/1kJWH5KOzKrgtTraz74tx2Yq6lFfSga2WKJnDryWur7M/edit) — public slide deck from the COVESA Commercial & Fleet Vehicles Expert Group workshop; includes CA DMV verifiable credentials presentation (Manu Sporny / CA DMV), agenda chaired by Paul Boyes; covers VSS crash signals, S2DM incident model, CA DMV credential vocabulary, and insurance/FNOL use cases
- [EU-California DMV, DPP and Business Wallet Use Case Sheet](https://docs.google.com/spreadsheets/d/1kKo0aDslEPJWpszQw9vQPbJNOeWc52T7NBXNEKJt2xs/edit) — ranked cross-jurisdiction use cases for CA DMV and EU/German VC interoperability including vehicle title, fleet compliance, EV charging, CARB Clean Truck Check, and customs/DPP credential flows
- [W3C VC v2.0 Recommendation (May 2025)](https://www.w3.org/TR/vc-data-model-2.0/) and [the VC 2.0 family announcement](https://www.w3.org/news/2025/the-verifiable-credentials-2-0-family-of-specifications-is-now-a-w3c-recommendation/)
- [Android Digital Credentials API (April 2025)](https://android-developers.googleblog.com/2025/04/announcing-android-support-of-digital-credentials.html)
- [OpenID4VP 1.0](https://openid.net/specs/openid-4-verifiable-presentations-1_0-final.html) and [OpenID4VCI 1.0](https://openid.net/specs/openid-4-verifiable-credential-issuance-1_0.html)
- [W3C Digital Credentials API](https://www.w3.org/TR/digital-credentials/) and [Android Digital Credentials documentation](https://developer.android.com/identity/digital-credentials)
- [W3C VCALM 1.0](https://www.w3.org/TR/vcalm-1.0/)
- [LFDT: OpenWallet Foundation to Move to LF Decentralized Trust (1 Sept 2026)](https://www.lfdecentralizedtrust.org/announcements/openwallet-foundation-to-move-to-lf-decentralized-trust) and [Digital Credential Frameworks](https://github.com/digital-credential-frameworks)
- [ISO 15118 – Plug & Charge](https://en.wikipedia.org/wiki/ISO_15118)
- [Self-Sovereign Identity for EV Charging (arXiv)](https://arxiv.org/html/2403.06632v1)
- [NCDOT: NC Turnpike Authority, Volvo Car USA and Mastercard launch in-car toll payment pilot (Sept 2025)](https://www.ncdot.gov/news/press-releases/Pages/2025/2025-09-04-ncta-volvo-mastercard-launch-pilot.aspx)
- [Mastercard in-car toll payment pilot (2025)](https://www.mastercard.com/us/en/news-and-trends/stories/2025/in-car-payments-toll-roads.html)
- [IETF RFC 9901: Selective Disclosure for JWTs (SD-JWT)](https://www.rfc-editor.org/info/rfc9901) and [SD-JWT VC draft](https://datatracker.ietf.org/doc/draft-ietf-oauth-sd-jwt-vc/) (RFC Editor queue, Dec 2026)
- [Commission Delegated Regulation (EU) 2025/656 amending AFIR Annex II (ISO 15118-20)](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=OJ:L_202500656)
- [Regulation (EU) 2024/1183 (eIDAS 2.0)](https://eur-lex.europa.eu/eli/reg/2024/1183/oj/eng)
- [IEEE 1609.2.1-2026](https://standards.ieee.org/ieee/1609.2.1/11855/)
- [TSA Digital ID participating states](https://www.tsa.gov/digital-id/participating-states)
- [OpenWallet Foundation](https://openwallet.foundation/)
- [5GAA: C-V2X Explained](https://5gaa.org/c-v2x-explained/)
- [5GAA: Credential Management Supporting V2X Commercial Deployments](https://5gaa.org/credential-management-supporting-v2x-commercial-deployments/)
- [5GAA: Securing North American V2X Deployments (SCMS Certificate Policy)](https://5gaa.org/events/5gaa-online-session-securing-north-american-v2x-deployments-introducing-the-5gaa-scms-certificate-policy/)
- [5GAA C-V2X Use Cases and Service Level Requirements Vol. I v2.0 (Jan 2025)](https://5gaa.org/content/uploads/2025/01/5gaa-c-v2x-use-cases-and-service-level-requirements-vol-i-v2.0.pdf)
- [5GAA: V2N2X Security, Privacy, and Data Quality](https://5gaa.org/v2n2x-security-privacy-and-data-quality/)
- [5GAA NR-V2X Direct Communication Evaluation (2024)](https://5gaa.org/content/uploads/2024/07/5gaa-wi-nr-v2x-eval.pdf)
- [NR Sidelink Performance Evaluation for 5G-V2X Services (MDPI 2023)](https://www.mdpi.com/2624-8921/5/4/92)
- [US DOT / ITS: Vehicle-to-Everything (V2X) Technology Executive Briefing (2025)](https://www.itskrs.its.dot.gov/briefings/executive-briefing/vehicle-everything-v2x-technology)
- [IEEE 1609.2 / SCMS for V2X Security (overview)](https://www.emergentmind.com/topics/security-credential-management-system-scms)
- [NIST: Public Safety Applications in 5G NR Systems with Sidelink](https://www.nist.gov/publications/towards-system-level-simulations-public-safety-applications-5g-nr-systems-sidelink)

---

## Revision Notes (2026-09-21)

The August 2026 draft was re-verified against the COVESA project pages and wiki, the COVESA vehicle-credentials-vocabulary repository, VSS 6.1, the relevant W3C/IETF/ISO/OpenID/EU texts, and each wallet project's repository. Corrections:

1. **COVESA VVC scope**: the vocabulary defines `VehicleRegistrationCredential`, `VehicleTitleCredential`, `VehicleInsuranceCredential` and `ProofOfInsuranceCredential` only. `fnolEndpoint`, incident/theft/FNOL credentials, EV contract, cargo manifest, driver endorsement and compliance-bundle types are proposals (mostly from the FNOL report), not released VVC terms; the text previously described `fnolEndpoint` as "active" and "existing".
2. **VSS signal paths**: `Vehicle.Chassis.Axle.Row1.Airbag.IsDeployed` does not exist (correct: `Vehicle.Cabin.Seat.Row1.DriverSide.Airbag.IsDeployed`); `Vehicle.ADAS.ABS.IsActive` → `IsEngaged`; the `Vehicle.OBD` branch was removed in VSS 6.0 (overlay only), so `Vehicle.OBD.*` references were replaced with `Vehicle.Diagnostics.*` / `Vehicle.Powertrain.*` / OBD overlay; the new VSS 6.1 `Vehicle.Safety` branch (`Rollover`, `IsFire`, `IsSubmersed`) was added to the eFNOL evidence set; `Vehicle.Driver.*` has no duty-status signals, so the ELD/HOS mapping now notes an extension is needed. The JSON example uses VC 2.0 `validFrom` instead of the VC 1.1 `issuanceDate`.
3. **Standards table**: SD-JWT is RFC 9901 (Nov 2025) but SD-JWT VC is still an Internet-Draft; ISO 18013-7 is a Technical Specification (ISO/IEC TS 18013-7:2025); OpenID4VP 1.0 final July 2025 and OpenID4VCI 1.0 final Sept 2025; eIDAS wallet deadline is 24 Dec 2026; the ISO 15118-20 requirement comes from Delegated Regulation (EU) 2025/656 (new or renovated public and private points from 1 Jan 2027) and mandates the communication standard rather than Plug & Charge as a service; IEEE 1609.2.1-2026 supersedes the 2022 edition; CCC Digital Key is at release 4.x, not 3.0; TSA acceptance is 21 states plus Puerto Rico.
4. **COVESA groups**: AOSP App Framework workstreams now include the COVESA SDK; In-Car Wallet leads (Mavi, Starfish) and core participants (Worldpay, Appsfactory, Endava) added, pending participants labelled, and the Plug & Charge demo described as planned rather than completed.
5. **Wallet projects**: Multipaz repository is `openwallet-foundation/multipaz` (OWF Growth since June 2026), supports mdoc and SD-JWT VC but not the W3C VC Data Model, and the `identity-android` module no longer exists; the EUDI reference wallet UI is EUPL-1.2, has no W3C VC support, builds on Multipaz, and is a reference rather than production software; Procivis One does not support AnonCreds and does include hardware key storage in its open-source core; SpruceID's Credible, mobile-sdk and didkit repositories are archived and the current stack is the pre-1.0 `sprucekit-mobile`; Bifold now supports mdoc and OID4VP 1.0 via Credo, uses hardware-backed keys for OID4VC binding, and was removed from the OWF active roster in June 2026. Added a note that none of the recommended primary libraries covers W3C VC 2.0 JSON-LD credentials on its own.
6. **Other**: W3C VC API is used by CA DMV's OpenCred verifier (the CA DMV Wallet app was built by SpruceID); the toll pilot parties are NC Turnpike Authority, Volvo Car USA and Mastercard (Sept 2025); NR-V2X range/latency figures are now attributed as typical values from 3GPP TS 22.186 and 5GAA evaluations rather than stated as fixed numbers; source URLs updated (Multipaz repo, SpruceID success story, added VVC, VSS, RFC 9901, EU regulations, IEEE 1609.2.1-2026, TSA).

---

## Revision Notes (2026-12-16)

Re-checked against the W3C VC completeness analysis (reviewed by the W3C VC Working Group chairs) and current project repositories. Changes:

1. **Standards table**: lists the VC 2.0 family as W3C Recommendations of 15 May 2025 (Data Integrity, EdDSA and ECDSA cryptosuites, JOSE/COSE, Bitstring Status List, Controlled Identifiers), notes the planned quick republication of Data Integrity and the EdDSA and ECDSA cryptosuites, and adds in-progress W3C work (BBS, Recognized Entities, VC Barcodes, Forgery Defense, Quantum-Resistant Cryptosuites, Render and Confidence Method), VCALM and the Digital Credentials API (Working Draft).
2. **SD-JWT and SD-JWT VC**: described as an IETF approach that competes with W3C JOSE/COSE rather than a W3C companion; SD-JWT VC is now approved and in the RFC Editor queue (draft -28, 30 Nov 2026). VCALM is stated to complement, not replace, the VC API.
3. **Android**: the Digital Credentials API documents SD-JWT VC and mdoc, not W3C VC Data Model credentials; wording on "VC presentation" corrected.
4. **Wallet projects**: Multipaz 0.103.0 (Dec 2026) with Linux NFC and BLE stacks and an app UX layer; EUDI wallet-core v1.0.0; SpruceKit Mobile 0.19.x; Bifold, Credo and ACA-Py repositories moved to the `digital-credential-frameworks` organization; OWF to be absorbed into LFDT on 1 January 2027; Procivis "eIDAS 2.0 compliant" softened to "aligned".
5. **Other**: TSA count is 22 states plus Puerto Rico (Utah ends 1 Jan 2027); UC-18 no longer claims a general in-vehicle EUDIW presentation requirement; cross-links to the completeness analysis, the VVC repository and other reports added.
