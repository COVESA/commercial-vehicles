# W3C Verifiable Credentials: Completeness, Decentralization and Ecosystem Readiness

*Analysis prepared December 2026. Background for public-sector digital credential programs (for example the Ontario Ministry of Transportation mobile driver's licence RFI 22363), motor vehicle agencies and fleet relying parties.*

## Summary

- **"Verifiable Credentials are not a finished standard" is a common misconception.** The W3C Verifiable Credentials (VC) Working Group publishes a *family* of specifications rather than one monolithic document. On 15 May 2025, seven of them became W3C Recommendations together. A W3C Recommendation is W3C's highest maturity level. The seven cover the data model, embedded and enveloping signatures, the EdDSA and ECDSA cryptosuites, revocation and status, and identifiers. DID Core has been a Recommendation since 2022.
- **The modular design is intentional.** Each layer can advance and be revised on its own. That is how the web stack is built: HTTP, TLS, DNS, X.509 and OAuth are separate specifications, and nobody calls the web incomplete. ISO mDL is also several documents. ISO/IEC 18013-5 covers proximity presentation only. Remote presentation is ISO/IEC TS 18013-7, a Technical Specification that itself relies on OpenID4VP, an OpenID Foundation specification.
- **What VC adds that the alternatives do not:**
  - verification without contacting the issuer ("no phone home");
  - one data model for people, organizations *and things*, such as vehicles;
  - JSON-LD vocabularies that any community can extend;
  - built-in internationalization;
  - royalty-free licensing under the W3C Patent Policy;
  - a choice of wallets and vendors.
- **VC and ISO mdoc work together.** The California DMV issues its digital driver's licence both as an ISO mdoc and as a W3C VC. Since late 2025 it has also printed a W3C VC barcode on new physical licences and ID cards. It uses W3C VCs for vehicle credentials as well. A credential-format-neutral architecture lets a jurisdiction meet AAMVA and ISO requirements for proximity identity checks, and use VCs for the wider set of driver, vehicle and business credentials.
- **The open vocabularies are in production and actively maintained.** They are the COVESA Vehicle Credentials Vocabulary (VVC) and the W3C CCG Verifiable Driver's License (VDL) vocabulary. Work on inspection and insurance First Notice of Loss (FNOL) credentials is under way. Mature open-source implementations exist, including the California DMV's own verifier.

## 1. The W3C VC specification family

### 1.1 Finished: W3C Recommendations

| Layer | Specification | Status |
|---|---|---|
| Data model | [Verifiable Credentials Data Model v2.0](https://www.w3.org/TR/vc-data-model-2.0/) | Recommendation, 15 May 2025 |
| Securing (embedded proofs) | [VC Data Integrity 1.0](https://www.w3.org/TR/vc-data-integrity/) | Recommendation, 15 May 2025 |
| Cryptosuite | [Data Integrity EdDSA Cryptosuites v1.0](https://www.w3.org/TR/vc-di-eddsa/) | Recommendation, 15 May 2025 |
| Cryptosuite, including selective disclosure | [Data Integrity ECDSA Cryptosuites v1.0](https://www.w3.org/TR/vc-di-ecdsa/) (P-256 and P-384, including `ecdsa-sd-2023`) | Recommendation, 15 May 2025 |
| Securing (enveloping) | [Securing VCs using JOSE and COSE](https://www.w3.org/TR/vc-jose-cose/) (JWS, SD-JWT, COSE) | Recommendation, 15 May 2025; republished as a Recommendation 13 Oct 2026, with an errata list |
| Revocation and status | [Bitstring Status List v1.0](https://www.w3.org/TR/vc-bitstring-status-list/) | Recommendation, 15 May 2025 |
| Identifiers and keys | [Controlled Identifiers v1.0](https://www.w3.org/TR/cid-1.0/) | Recommendation, 15 May 2025 |
| Identifiers | [Decentralized Identifiers (DID) v1.0](https://www.w3.org/TR/did-core/) | Recommendation, 19 Jul 2022 |

VC Data Integrity and the EdDSA and ECDSA cryptosuites are due for a quick republication in response to recent developments in cryptography. The republication moves their cryptographic algorithms to safer choices without touching the data model or the other Recommendations (section 1.4).

Non-normative guides: the [Verifiable Credentials Overview](https://www.w3.org/TR/vc-overview/) (v1.0 Group Note, 30 Jul 2026; v1.1 published 16 Sep 2026) maps the whole family, and [Verifiable Credentials Use Cases](https://www.w3.org/TR/vc-use-cases/) (Group Note, 9 Dec 2026) lists the requirements it serves.

Announcement: [The Verifiable Credentials 2.0 family of specifications is now a W3C Recommendation](https://www.w3.org/news/2025/the-verifiable-credentials-2-0-family-of-specifications-is-now-a-w3c-recommendation/) (W3C, 15 May 2025). The accompanying [press release](https://www.w3.org/press-releases/2025/verifiable-credentials-2-0/) includes testimonials from W3C Members that implement the specifications.

### 1.2 Companion specifications from other bodies that complete the stack

| Function | Specification | Status |
|---|---|---|
| Issuance protocol | [OpenID for Verifiable Credential Issuance 1.0](https://openid.net/specs/openid-4-verifiable-credential-issuance-1_0.html) | OpenID Foundation Final, 16 Sep 2025 |
| Presentation protocol | [OpenID for Verifiable Presentations 1.0](https://openid.net/specs/openid-4-verifiable-presentations-1_0-final.html) | OpenID Foundation Final, Jul 2025 |
| Browser and OS wallet API | [W3C Digital Credentials API](https://www.w3.org/TR/digital-credentials/) | Working Draft (Dec 2026), shipping in Chrome |

OpenID4VCI and OpenID4VP carry **all three** major formats: W3C VC, IETF SD-JWT VC and ISO mdoc. The Digital Credentials API is format-agnostic. The protocol layer is therefore shared, and the choice of credential format is not a lock-in decision.

**IETF SD-JWT is not a companion specification.** [SD-JWT (RFC 9901)](https://www.rfc-editor.org/info/rfc9901) and the SD-JWT VC credential format built on it were developed at the IETF as a separate approach. They compete with the W3C [Securing VCs using JOSE and COSE](https://www.w3.org/TR/vc-jose-cose/) Recommendation rather than completing it. SD-JWT VC is treated as an alternative format in section 2.

### 1.3 In progress (stated openly)

| Specification | Status | Note |
|---|---|---|
| [Data Integrity BBS Cryptosuites](https://www.w3.org/TR/vc-di-bbs/) | Candidate Recommendation Draft, 10 Sep 2026 (last CR Snapshot 4 Apr 2024) | Unlinkable selective disclosure. Depends on IETF BBS signature drafts. BLS12-381 is not yet a NIST-approved curve. |
| [VC JSON Schema](https://www.w3.org/TR/vc-json-schema/) | Candidate Recommendation | Structural validation |
| [DID Resolution](https://www.w3.org/TR/did-resolution/), [DID 1.1](https://www.w3.org/TR/did-1.1/) | Candidate Recommendation | Not needed when issuer keys are published over HTTPS or in a trust registry |
| [VCALM 1.0](https://www.w3.org/TR/vcalm-1.0/) | Working Draft | HTTP APIs for issue, verify and exchange. It complements, rather than replaces, the earlier VC API work. OpenID4VCI and OpenID4VP are the Final alternatives for issuance and presentation. |
| [Recognized Entities v1.0](https://www.w3.org/TR/vc-recognized-entities-1.0/) | Working Draft, 9 Dec 2026. Transition to Candidate Recommendation approved; CR publication expected in the second half of December 2026. | Links an issuer or credential to a credential from another organization that recognizes it, for example a conformity body linked to its national accreditation. Designed to interoperate with X.509 certificate authority lists and ETSI Trust Service Lists. A threat model is in development alongside it. |
| [Verifiable Credentials Data Model v2.1](https://www.w3.org/TR/vc-data-model-2.1/) | Working Draft, 29 Nov 2026 | Minor revision of v2.0, planned for completion in 2027 (stated in the W3C submission to ISO/IEC JTC 1). v2.0 remains the Recommendation. |
| [VC Barcodes 1.0](https://www.w3.org/TR/vc-barcodes-1.0/) | Recommendation track, with a published [threat model](https://w3c.github.io/vc-barcodes/threat-model/) | Secures physical documents such as driver's licences by placing a signed VC in the card's barcode (PDF417 and MRZ), revocable through Bitstring Status List. The California DMV has printed it on new licences and ID cards since late 2025 ([W3C, 7 Oct 2026](https://www.w3.org/press-releases/2026/data-breaches-identity-theft-and-revocation-a-real-world-case-study-on-why-w3c-is-developing-verifiable-credential-barcodes/)). |
| [VC Forgery Defense 1.0](https://www.w3.org/TR/vc-forgery-defense-1.0/) | Working Draft, 25 Aug 2026 | An essential building block. Issuers publish indexed lists of compact cryptographic witnesses, so a verifier can confirm a credential was genuinely issued and not forged by an attacker holding the issuer's signing key. The witness list is itself a verifiable credential and can be signed with a post-quantum scheme. That gives quantum-resistant authenticity to credentials already signed with conventional algorithms, complementing the Quantum-Resistant Cryptosuites. It can work alongside an existing Bitstring Status List without changing the protected credential. |
| Bitstring Status List v1.1 | In development | Revision of the v1.0 Recommendation |
| [Quantum-Resistant Cryptosuites v1.0](https://www.w3.org/TR/vc-di-quantum-resistant-1.0/) | First Public Working Draft, 16 Jun 2026. Its status section calls it experimental and not for production use. | Data Integrity cryptosuites using post-quantum signature algorithms: ML-DSA (including a selective-disclosure suite), SLH-DSA, Falcon and SQIsign |
| [VC Render Method](https://www.w3.org/TR/vc-render-method/) | Working Draft | How a credential is displayed to people, for example in a wallet or on paper |
| [VC Confidence Method](https://www.w3.org/TR/vc-confidence-method/) | Working Draft | How a verifier gains confidence in the holder or subject, for example holder binding |

**Conclusion.** Every layer a production deployment needs is final today. That covers the data model, signatures (Data Integrity or JOSE/COSE), selective disclosure (ECDSA-SD or SD-JWT), status and revocation, issuer identifiers, and issuance and presentation protocols (OpenID4VCI and OpenID4VP). The in-progress items add capabilities, such as BBS unlinkability and post-quantum suites. None of them is a prerequisite.

### 1.4 Why the modular approach is a strength

- **Independent maturity.** Under the W3C Process, a finished layer is not held back by one still being designed. The 15 May 2025 publication shows this: seven specifications reached Recommendation together, while BBS continued on its own track.
- **Crypto-agility.** New cryptosuites, including post-quantum ones, slot in without changing the data model or the credentials vocabulary. A monolithic specification has to be reopened as a whole to change its cryptography. The planned republication of Data Integrity and the EdDSA and ECDSA cryptosuites (section 1.1) shows this in practice: the algorithms move to safer choices while every other Recommendation stays unchanged.
- **Choice of securing mechanism.** Deployers can use Data Integrity (JSON-LD, and selective disclosure through ECDSA-SD or BBS) or JOSE/COSE (JWT and SD-JWT tooling). Both are Recommendations.
- **Separate governance of vocabularies.** Communities extend the data model with their own vocabularies, such as VDL for driver's licences and VVC for vehicles. They need no new W3C or ISO work item.
- **Interoperability is tested.** The [VCDM 2.0 interoperability report](https://w3c.github.io/vc-data-model-2.0-test-suite/) (Dec 2026) lists 11 implementers. Each cryptosuite and the status list have their own W3C test suites.

### 1.5 Misconceptions and the facts

| Claim | Fact |
|---|---|
| "VC is not a real or finished standard." | VCDM 2.0 and six companion specifications are W3C Recommendations (May 2025), W3C's highest maturity level. |
| "It's a pile of specs, so it's incomplete." | The layering is deliberate and mirrors the web stack. Every layer needed for deployment is final (section 1.3). |
| "ISO 18013-5 is the only mDL standard." | 18013-5 covers in-person (proximity) presentation. Remote presentation is ISO/IEC TS 18013-7, a Technical Specification rather than a full International Standard, which uses OpenID4VP. California issues both mdoc and W3C VC forms of the same licence. |
| "ISO is the mature option, VC the immature one." | The second edition of 18013-5 is at DIS, so it is under revision, and 18013-7 is a TS. Both ecosystems are evolving. NIST's NCCoE notes that 18013-7 implementations are still diverging. |
| "VC doesn't scale because it phones home." | It does not. Issuer keys, status lists and linked resources such as JSON-LD context files are fetched occasionally, then cached. After that any number of credentials verify locally. |
| "JSON-LD makes VC insecure." | Digests of externally linked resources can be included in the credential, so changed resources are detectable. The specification publishes hashes of the core context files, and the same practice is encouraged for other vocabularies. |
| "VC has no way to discover anything about the issuer." | The Recognized Entities specification (section 1.3) links an issuer or credential to another organization's credential that recognizes it, and is designed to interoperate with X.509 CA lists and ETSI Trust Service Lists. It is still a Working Draft. Issuer keys can be discovered today through the finished Controlled Identifiers and DID specifications, web PKI or a jurisdictional trust registry. |
| "A digitally signed credential or barcode cannot be misused." | A signature proves the data is genuine, not that the person presenting it is entitled to it. Signed barcodes and document images can be copied, and a copy passes signature checks. In September 2026, scans of over 150 million US and Canadian driver's licences were reportedly offered for sale after an identity-verification service was compromised. The defence is issuer-controlled revocation: once a document is known to be compromised, a status check through Bitstring Status List makes every later verification fail ([W3C, 7 Oct 2026](https://www.w3.org/press-releases/2026/data-breaches-identity-theft-and-revocation-a-real-world-case-study-on-why-w3c-is-developing-verifiable-credential-barcodes/)). |
| "JSON-LD is too heavy." | It is a fair point for some pipelines. W3C also standardizes JOSE/COSE securing, which needs no canonicalization, and CBOR-LD for compact barcodes. |

### 1.6 Adoption beyond California and ISO submission

- W3C has submitted VCDM 2.0 to ISO/IEC JTC 1 under the Publicly Available Specification (PAS) process, for transposition into an International Standard. This is described in the submission's explanatory report. The outcome of the ballot was **not verified**.
- The report cites these deployments. They are self-reported by W3C and the deployers and were **not independently verified**:
  - California DMV: driver's licences as both mdoc and W3C VC; vehicle titles issued only as W3C VC.
  - MOSIP: about 180 million users of W3C VC for national identity.
  - Conexxus and the National Association of Convenience Stores (NACS): several deployments, including TruAge.
  - GS1: being brought into production to verify identifiers of products, medicines, shipments, locations and businesses ([GS1 VC vocabulary](https://ref.gs1.org/gs1/vc/)). In May 2025, after a number of pilots, GS1 described its implementation as cautious for now, in anticipation of a larger rollout.
  - [UN Transparency Protocol](https://untp.unece.org/docs/specification/) for product verification and Digital Product Passports.
  - Government of Brazil: rollout under way for a farmers' payment system.
  - California Career Passport: names W3C VCDM 2.0 and Open Badges 3.0 as preferred standards.
- The VCDM 2.0 report also lists COVESA's vehicle registration and insurance credentials as a use of VC that has little overlap with ISO/IEC 18013 and 23220.
- Where VC is stronger than mdoc: linked graphs of credentials (for example a conformity certificate linked to the issuer's accreditation), data that follows several vocabularies, and vocabularies that need no central registration. SD-JWT VC and mdoc are designed mainly for simple, discrete proof of facts. Limiting an ecosystem to one of the three formats disadvantages some stakeholders.

## 2. Benefits of VC over the alternatives

| Dimension | W3C VC 2.0 | ISO 18013-5/-7 mdoc | IETF SD-JWT VC | AnonCreds | Platform wallet only | Central "phone-home" verification |
|---|---|---|---|---|---|---|
| Verifier contacts issuer | No | No in device retrieval. The optional server retrieval mode is contested. | No | Ledger lookups | Depends on the platform | Yes, by design |
| Credentials about things and organizations (vehicles, fleets) | Yes. The holder need not be the subject (VCDM 2.0). | Person- and doctype-centric | Possible | Possible | Consumer-oriented | n/a |
| Extensibility | Open JSON-LD vocabularies; any community | Namespaces governed by ISO and AAMVA | `vct` types | Ledger schemas | Platform decides | n/a |
| Internationalization | Built in: language and text direction, multilingual names and descriptions (VCDM 2.0 §11) | Limited | Application level | Limited | Platform | n/a |
| Selective disclosure | ECDSA-SD (Rec), SD-JWT via JOSE/COSE (Rec), BBS (CR) | Per-element salted hashes | Salted hashes | Zero-knowledge proofs | Varies | None |
| Unlinkability | Strong with BBS. Otherwise mitigated by batch issuance. | Mitigated by batch issuance | Mitigated by batch issuance | Strong | n/a | Poor |
| In-person proximity (NFC/BLE) | Possible; less mature | **Strongest**; AAMVA, TSA, platform wallets | Not designed for it | Weak | Strong (via mdoc) | n/a |
| Licensing | Royalty-free under the [W3C Patent Policy](https://www.w3.org/policies/patent-policy/) | ISO/IEC terms | IETF, free | Open source | Proprietary | n/a |
| Vendor and wallet choice | Many interoperable implementations | Many | Many | Few | Platform gatekeeping | Single provider |

### 2.1 Decentralized by design

- In the VC model, the issuer signs and the holder keeps the credential and decides when to present it. The verifier checks the signature locally against published issuer keys.
- **The issuer never learns where, when or to whom a credential was shown.** This is the strongest privacy property a government issuer can offer. It also lets the government *demonstrate*, rather than only promise, that it cannot track residents.
- That matters in Ontario: since 1 July 2025, FIPPA, as amended by Bill 194, requires a privacy impact assessment before personal information is collected.
- Revocation through [Bitstring Status List](https://www.w3.org/TR/vc-bitstring-status-list/) uses herd privacy: a verifier downloads a list covering many credentials, not one record. Its residual risks are documented openly (see [issue #146](https://github.com/w3c/vc-bitstring-status-list/issues/146)).
- Verification works **offline** with cached issuer keys and status lists. That suits roadside checks, remote work sites and northern routes.
- **Revocation freshness is a deployment choice.** The issuer can revoke a credential in real time, but an offline verifier only sees the revocation once it refreshes its cached status list. The refresh interval therefore sets the worst-case staleness at an offline check. A jurisdiction should set a maximum cache age for verifiers, shorter for high-risk checks.
- **A stolen issuer key need not be fatal.** In a decentralized model the verifier trusts the issuer's signature. [VC Forgery Defense](https://www.w3.org/TR/vc-forgery-defense-1.0/) lets the issuer also publish a list of witnesses for the credentials it really issued, so a verifier can reject credentials an attacker signed with a stolen key. Like the status list, a witness list covers a large batch of credentials (at least 131,072 entries), so fetching it does not reveal which credential is being checked. Verifiers are advised to cache the lists.
- Issuer keys can be discovered through web PKI, DIDs or a jurisdictional trust registry. No central ledger and no single vendor sits in the verification path.
- Canada's [DIACC Pan-Canadian Trust Framework, Trust Registries](https://diacc.ca/wp-content/uploads/2024/10/PCTF-Trust-Registries_Final-Rec-V1.0_Compressed_ENG.pdf) uses the same issuer–holder–verifier model.

### 2.2 One stack for drivers, vehicles and businesses

- An mDL program builds issuance, key management, a trust registry and verification. Those are the expensive parts.
- With VCs, the same infrastructure and verifier code can carry:
  - the licence and CDL endorsements;
  - vehicle registration and title;
  - proof of insurance;
  - inspection results;
  - operator and carrier credentials.

  Each new credential type then costs little more.
- A fleet can be the *holder* of its vehicles' credentials, and a vehicle can be the *subject*. mdoc's person-centric doctype model does not cover that case naturally.

### 2.3 Open, royalty-free and free of lock-in

- W3C Recommendations carry a royalty-free patent commitment, and anyone can read and implement them free of charge.
- Open vocabularies, and the presentation protocols shared across formats, let a jurisdiction change wallet or verifier vendors without re-issuing credentials or rewriting relying-party integrations.

### 2.4 Being fair to mdoc

mdoc is the right format for in-person identity checks today, because:

- the AAMVA mDL Implementation Guidelines and the VICAL trust list are built on it;
- TSA readers accept it;
- Apple and Google Wallet support it natively;
- it has mature NFC and BLE profiles.

**California's approach is the recommended pattern: multi-format issuance.** One issuer key hierarchy and one set of data elements produce:

- an ISO mdoc for proximity and platform wallets;
- a W3C VC for web, business and vehicle-related use;
- a W3C VC barcode on the physical card, revocable through the same status mechanism;
- optionally, an SD-JWT VC for alignment with the EU wallet.

Jurisdictions should require device retrieval only, so that verifiers never call back to the issuer.

## 3. California DMV–originated open specifications

The California DMV issues its digital licence in two forms, and both use open vocabularies that Ontario or any jurisdiction can adopt and help shape. Since late 2025 it has also secured new physical licences and ID cards with a W3C VC barcode (section 1.3).

### 3.1 W3C CCG Verifiable Driver's License (VDL) Vocabulary v2.0: the "W3C mDL"

- Specification: <https://w3c-ccg.github.io/vdl-vocab/> (namespace `https://w3id.org/vdl/v2`). Repository: <https://github.com/w3c-ccg/vdl-vocab>.
- Expresses the ISO/IEC 18013-5 mDL data elements, with the same identifiers and meanings, as a W3C VC (`Iso18013DriversLicenseCredential`).
- The repository states: "The California DMV uses it in production for the digital driver's license in the CA DMV App." Version 2.0 was published on 25 Nov 2026.
- It includes an AAMVA extension with CDL indicator and endorsement fields. The extension currently tracks AAMVA Guidelines v1.2; updating it to v1.6 is open work that anyone can contribute.
- Lead editor: Manu Sporny (Digital Bazaar). Licensed under the W3C Software and Document License. Last updated 25 Nov 2026.

### 3.2 COVESA Vehicle Credentials Vocabulary (VVC)

- Specification: <https://covesa.github.io/vehicle-credentials-vocabulary/> (namespace `https://w3id.org/vvc`). Repository: <https://github.com/COVESA/vehicle-credentials-vocabulary>.
- Contributed by the State of California to COVESA, the Connected Vehicle Systems Alliance, in 2026. The original repository is [stateofca/vehicle-credentials-vocabulary](https://github.com/stateofca/vehicle-credentials-vocabulary).
- Covers `VehicleTitleCredential`, `VehicleRegistrationCredential`, `ProofOfInsuranceCredential` and `VehicleInsuranceCredential`.
- Releases:
  - v1rc4 added insurance fields that cover Canadian practice (`issuingBureau`, `jurisdictionValidity`, coverage limits, minimum legal coverage).
  - v1rc5 (19 Oct 2026) aligned terminology with AAMVA and NMVTIS.
  - v1 is staged.
- Open issue [#1](https://github.com/COVESA/vehicle-credentials-vocabulary/issues/1) collects minimum proof-of-insurance data requirements across US states, **Canadian provinces** and the EU.
- **Editors include Ted Guild (Geotab)** alongside Manu Sporny (Digital Bazaar). MPL-2.0 licence; semantic versioning with release candidates; published JSON-LD contexts; public issue tracker.
- The California DMV Wallet already holds vehicle title and registration credentials, both in production.
- Background: the [VVC explainer](vehicle-verifiable-credentials-explainer.md) and the business cases for [motor vehicle agencies](dmv-vvc-adoption-business-case.md), [OEMs](oem-vvc-adoption-business-case.md) and [insurers](vc-automotive-insurance-business-case.md).

### 3.3 Planned extensions

Both are developed in the [COVESA commercial-vehicles](https://github.com/COVESA/commercial-vehicles) repository:

- **Vehicle inspection credential.** See the [data requirements](vehicle-inspection-credential-data-requirements.md).
  - A proposed `VehicleInspectionCredential` built on the VVC namespace.
  - Requirements surveyed across the US, Canada (including Ontario DriveON and the Safety Standards Certificate, and NSC Standard 13 commercial inspections), the EU and Asia.
  - A draft VSS overlay so that connected vehicles can produce inspection evidence automatically, including for automated vehicles.
  - The [status of the credential and the standards it relies on](vehicle-inspection-credential-data-requirements.md#status-of-the-credential-and-the-standards-it-relies-on), including Recognized Entities for accredited stations and VC Barcodes for printed certificates.
- **Insurance First Notice of Loss (FNOL).** See the [FNOL standards analysis](connected-vehicle-fnol-vc-standards.md).
  - FNOL endpoint and consent terms on proof-of-insurance credentials. The insurer view is in the [insurance business case](vc-automotive-insurance-business-case.md).
  - An in-vehicle prototype planned on the COVESA Android Automotive (AOSP) track. See the [AOSP wallet use cases and standards](aosp-vc-wallet-use-cases-standards.md).

Regional requirements, such as Ontario licence classes, the Z air-brake endorsement, CVOR, the vehicle permit and DriveON inspections, belong in these vocabularies. The editors and the participating organizations are willing to address them. Changes are proposed through GitHub issues and pull requests and reviewed in the open.

### 3.4 California DMV open-source software

- [OpenCred](https://github.com/stateofca/opencred) (BSD-3-Clause): CA DMV's verifiable-credential verifier, supporting OpenID4VP and DCQL. Release 10.6.2 came out on 2 Dec 2026, and the project has 19 contributors.
- [cadmv-dlid-verifier-sdk](https://github.com/stateofca/cadmv-dlid-verifier-sdk) (BSD-3-Clause): verification of California DL/ID cards.

## 4. Open-source W3C VC implementations a vendor can leverage

| Project | Steward | Licence | Language | Notes |
|---|---|---|---|---|
| [digitalbazaar/vc](https://github.com/digitalbazaar/vc), [data-integrity](https://github.com/digitalbazaar/data-integrity), [ecdsa-sd-2023](https://github.com/digitalbazaar/ecdsa-sd-2023-cryptosuite), [bbs-2023](https://github.com/digitalbazaar/bbs-2023-cryptosuite), [vc-bitstring-status-list](https://github.com/digitalbazaar/vc-bitstring-status-list) | Digital Bazaar (W3C specification editors) | BSD-3 | JavaScript | Reference-quality implementations of the W3C Recommendations |
| [spruceid/ssi](https://github.com/spruceid/ssi), [SpruceKit Mobile](https://github.com/spruceid/sprucekit-mobile) | SpruceID (built the CA DMV Wallet) | Apache-2.0 | Rust, Swift, Kotlin | VC, JOSE/COSE, SD-JWT, mdoc; very active (Dec 2026) |
| [Credo](https://github.com/digital-credential-frameworks/credo-ts), [ACA-Py](https://github.com/digital-credential-frameworks/acapy), [Bifold wallet](https://github.com/digital-credential-frameworks/bifold-wallet) | `digital-credential-frameworks` GitHub organization (moved from the OpenWallet Foundation in Nov 2026) | Apache-2.0 | TypeScript, Python | OpenID4VCI/VP, SD-JWT VC, mdoc, W3C VC |
| [Multipaz](https://github.com/openwallet-foundation/multipaz) | OpenWallet Foundation (from Google; OWF moves into LF Decentralized Trust on 1 Jan 2027) | Apache-2.0 | Kotlin | ISO 18013-5/-7 mdoc and the Digital Credentials API, for the mdoc side of dual issuance |
| [walt.id identity](https://github.com/walt-id/waltid-identity) | walt.id | Apache-2.0 | Kotlin | Issuer, verifier and wallet APIs; all three formats |
| [Veramo](https://github.com/decentralized-identity/veramo) | Decentralized Identity Foundation | Apache-2.0 | TypeScript | Modular VC/DID agent |
| [Traction](https://github.com/bcgov/traction), [BC Wallet](https://github.com/bcgov/bc-wallet-mobile), [vc-authn-oidc](https://github.com/bcgov/vc-authn-oidc) | **Province of British Columbia** | Apache-2.0 | TypeScript, Python | A Canadian government precedent for open-source credential infrastructure |
| [Learner Credential Wallet](https://github.com/digitalcredentials/learner-credential-wallet) | MIT Digital Credentials Consortium | MIT | TypeScript | VC wallet |
| [Inji Wallet](https://github.com/inji/inji-wallet) | MOSIP | MIT | TypeScript | National-scale VC wallet; OpenID4VCI |
| [OpenCred](https://github.com/stateofca/opencred) | California DMV | BSD-3 | JavaScript | Production government verifier |
| [VCDM 2.0 test suite](https://github.com/w3c/vc-data-model-2.0-test-suite) | W3C VC WG | W3C | JavaScript | Conformance testing for procurement acceptance |

Project status, licences and recent releases are compared in [Open-source wallets for AOSP](aosp-open-source-wallets-comparison.md).

A vendor selected by a jurisdiction does not need to build credential cryptography, status lists or protocol handling from scratch. That lowers cost and risk and avoids lock-in to proprietary code. Public procurement can require conformance to the W3C test suites and the OpenID Foundation conformance tests.

## 5. Recommendations for jurisdictions

1. **Architect for multiple formats and multiple credentials.** Issue the mDL as an ISO mdoc to meet AAMVA and ISO requirements. Also issue it as a W3C VC using the VDL vocabulary, and use the same issuance and trust infrastructure for vehicle and business credentials. Present all of them through OpenID4VP and the Digital Credentials API.
2. **Adopt the open, community-governed vocabularies:** VDL for the licence, VVC for vehicles. Contribute regional extensions rather than defining proprietary schemas.
3. **Require no-phone-home verification.** Use device retrieval only, privacy-preserving status lists, and issuer keys published in a trust registry.
4. **Separate driving privileges from identity,** so that suspensions and class changes do not revoke proof of identity.
5. **Require conformance testing** against the W3C and OpenID Foundation test suites, and encourage vendors to build on maintained open-source components.
6. **Secure the physical card too.** Print a W3C VC barcode on the physical licence, tied to the same status list as the mDL. Then one revocation invalidates both the card and the mDL when a document is compromised.

## 6. Open items before citing externally

- The VVC specification page still says "This is an experimental vocabulary." A fix is proposed in [COVESA/vehicle-credentials-vocabulary#17](https://github.com/COVESA/vehicle-credentials-vocabulary/pull/17).
- US state, TSA and international status is tracked in the [digital driver's licence global status](vc-driver-license-global-status-2025.md) report.
- Figures for California DMV mDL adoption differ between sources: about 1.9M provisioned (DMV pilot report, June 2026) versus more than 3.5M applications (Governor's release, July 2026). Quote one, with its source.
- Check whether the Sep 2026 ISO announcement on sponsored free access to the 18013 and 23220 series applies, before contrasting the access terms of ISO and W3C.
- The ISO/IEC JTC 1 PAS submission of VCDM 2.0 (section 1.6): confirm ballot status before citing it.
- Recognized Entities: confirm the Candidate Recommendation has been published (expected late December 2026). The adoption figures in section 1.6 come from the W3C submission document and need independent sources before external use.
- Status of BBS (Candidate Recommendation) and SD-JWT VC (IETF Internet-Draft) as of the citation date.
- Confirm the current maturity of VC Barcodes and Bitstring Status List v1.1, and check for drafts of VC Forgery Defense and Quantum-Resistant Cryptosuites newer than those cited (section 1.3).
- VCALM: confirm with the editors how it relates to the earlier VC API before describing it in detail.
- Republication of Data Integrity, EdDSA and ECDSA (section 1.1): confirm the date and the algorithm changes before citing them.
- The September 2026 breach of over 150 million licence scans (section 1.5) is based on initial reporting as summarized by W3C. Check for later reporting before citing figures or the source of the breach.
- GS1 status (section 1.6): use "being brought into production" only if the JTC 1 submission or a newer GS1 source says so; the May 2025 release describes cautious implementation after pilots.

## Related reports in this repository

- [Vehicle Verifiable Credentials explainer](vehicle-verifiable-credentials-explainer.md)
- [Why motor vehicle agencies should adopt VVC](dmv-vvc-adoption-business-case.md)
- [OEM VVC adoption business case](oem-vvc-adoption-business-case.md)
- [VC automotive insurance business case](vc-automotive-insurance-business-case.md)
- [Digital driver's licence global status](vc-driver-license-global-status-2025.md)
- [Open-source wallets for AOSP](aosp-open-source-wallets-comparison.md)
- [AOSP VC wallet use cases and standards](aosp-vc-wallet-use-cases-standards.md)
- [Connected-vehicle FNOL and VC standards](connected-vehicle-fnol-vc-standards.md)
- [Vehicle inspection credential data requirements](vehicle-inspection-credential-data-requirements.md)
- [Insuring autonomous vehicles: data requirements (whitepaper)](COVESA_Whitepaper_Insuring_Autonomous_Vehicles_Data_Requirements.md)
