# Curve Logging: Efficient Vehicle Data That Is Also the Right Data

**COVESA Commercial and Fleet Vehicle Expert Group**
**Date:** December 2026
**Audience:** OEM connected-services and data-platform decision makers, fleet operators, insurers, maintenance providers

## Summary

- **Bounded error.** Every sample the device reads is reproduced within a tolerance the data consumer chooses, in the signal's own units.
- **Far less data.** 76 to 99.5 percent fewer points in published and reproducible tests. The saving grows with the source rate: a 50 Hz speed trace drops from 13,520 samples to 65 points, and seven fleet signals from a 4.2-hour truck drive drop from about one million samples to 4,517 points.
- **The kept points are the events.** A point is kept only where the signal departs from a straight line, which is where braking, turns and temperature climbs happen.

Curve logging is an adaptive data-collection method, derived from the Ramer-Douglas-Peucker (RDP) line-simplification algorithm. It buffers raw samples and keeps a sample only when it deviates by more than a per-signal tolerance (epsilon) from the straight line between the last kept point and the newest sample. It runs in production on Geotab GO devices, is open source under MPL-2.0, is a defined subscription filter in VISS, and is the sampling method the COVESA Fleet Management Data (FMD) sheet recommends for continuous signals. The less obvious point, and the one this report presses, is that the points curve logging keeps are exactly the moments a fleet, insurer, OEM service or maintenance shop cares about. Efficiency and usefulness are the same selection rule.

## Related resources

- Geotab curve library (Python and Rust, MPL-2.0): <https://github.com/Geotab/curve>
- Geotab, "How the curve algorithm for GPS logging works" (Neil Cawse): <https://www.geotab.com/blog/gps-logging-curve-algorithm/>
- Geotab Developers, "GO device logging": <https://geotab.github.io/sdk/software/guides/go-device-logging/>
- Geotab white paper, "Putting fleet data quality to the test for risk management" (Mecanica closed-track test): <https://www.geotab.com/white-paper/fleet-data-quality/>
- COVESA VISS v3.2 Core, "Curve logging Filter Operation": <https://raw.githack.com/COVESA/vehicle-information-service-specification/v3.2/spec/VISSv3.2_Core.html> (W3C-hosted VISSv2 text: <https://w3c.github.io/automotive/spec/VISSv2_Core.html>)
- COVESA Fleet Management Data sheet (curve error threshold column): <https://docs.google.com/spreadsheets/d/1FMtSLhJy1REgadlnSwAqPX7r57rqdLYyw4W7ZsWyg8E>
- IETF draft, "Sampling With Purpose" (T. Guild): [draft-data-sampling-connected-vehicles.md](draft-data-sampling-connected-vehicles.md)
- Eclipse Kuksa databroker with a VISS `curvelog` filter (Apache-2.0, proposed upstream): <https://github.com/tguild/kuksa-databroker/tree/viss-curvelog>
- Demo that reproduces the speed figures and the chart below with the Kuksa databroker: [demos/kuksa-curvelog](../demos/kuksa-curvelog/README.md)
- COVESA VISSR reference server, Go `curvelog` implementation: <https://github.com/COVESA/vissr/blob/master/server/vissv2server/serviceMgr/curvelog.go>
- Eclipse SDV Fleet Management Blueprint (Bosch/ETAS curve prototype, PR #48, closed without merging): <https://github.com/eclipse-sdv-blueprints/fleet-management>
- Companion analyses in this folder: [VSS_Sampling_Standards_Survey.md](VSS_Sampling_Standards_Survey.md), [Data_Collection_Conventions_Assessment1.md](Data_Collection_Conventions_Assessment1.md)
- Decks (Google Slides, public): [Curve logic overview](https://docs.google.com/presentation/d/1cWnuzOzprRDikuSpbKicJ3dVMkGBQssPc4E3fuFU0HU), [CCS / W3C VISS: access control and curve logging](https://docs.google.com/presentation/d/1Z6oew3Ub9Icw5Gi-tR_QwwCkaP97qErSZAuVBqvrVDU), [Commercial Vehicle Overview, COVESA Spring AMM 2024](https://docs.google.com/presentation/d/12t8N8QbB2E-CtRSHJ8uq3xFoquRqdOJSfm4KgYOy7Tg) (slide 15, how curve logging works; also OEM and fleet testimonials), [VISS overview and current status](https://docs.google.com/presentation/d/1RYgy9oGLRm7t8haYbKqOQhkQZEhoEvjCPZuxbD1F-lg)
- [COVESA Commercial Vehicle BoF overview deck](https://docs.google.com/presentation/d/1zLbYQEsAZ2ULSroFDKla5FGYbS_25X5lKCUzDcCH6AM) (why fleets need standardized OEM data, pillars, use case to signal to sampling chain)
- [FMD guidelines business case](fmd-guidelines-business-case.md)
- [VSS adoption indicators](vss-adoption-indicators.md)

## How it works

RDP was published in the 1970s to simplify coastlines on maps; curve logging applies it to a signal plotted against time. The device buffers raw samples, draws a straight line from the first kept point to the newest sample, and finds the buffered point furthest from that line. If that distance exceeds epsilon, the point is kept and the two sub-segments are checked the same way; if not, everything between the endpoints is dropped. Geotab's implementation measures vertical distance for scalar signals, so epsilon is expressed in the signal's own units (km/h, V, degrees C), and perpendicular distance for GPS, where both axes share units.

![Vehicle speed, raw samples in grey and curve-logged points in blue, for a 1 Hz delivery route (472 samples to 95 points) and a 50 Hz drive (13,520 samples to 45 points), both at maxerr 3.8 km/h with the Geotab curve library](images/curve-logging-speed.svg)

*Both traces at the FMD speed tolerance of 3.8 km/h, reduced with Geotab's open-source curve library ([Geotab/curve](https://github.com/Geotab/curve), MPL-2.0) using vertical distance. Cruising and standing still collapse to a few points; acceleration, braking and stops keep theirs. The Kuksa VISS `curvelog` filter in the table below keeps 98 and 65 points on the same traces: it implements the plain buffered RDP the VISS specification describes, while the Geotab library also carries points across buffers (its run-on logic), so a long steady stretch does not need a point at every buffer boundary.*

Two properties matter. First, the error is bounded: a signal reconstructed by linear interpolation between kept points is within epsilon of every original sample. That bound applies to the samples the device read. Curve logging cannot recover anything that happened between samples, so it works on top of a fast source rate, not instead of one. Second, the reference is the interpolated path, not the last transmitted value. A conventional deadband (OPC UA, LwM2M, BACnet, IEC 61850) retransmits every step of a slow ramp; curve logging sends a ramp as two points and still catches a spike that returns to baseline. None of the 34 vehicle and IoT standards surveyed in this folder has a collection trigger that works this way. The closest relative is swinging-door trending in industrial process historians, which also bounds error against an interpolated path but decides in a single pass; RDP over a buffer can choose better points because it sees the whole buffer.

The cost is delay. Points are sent when a buffer of `bufsize` samples fills, so a 1 Hz signal with a 50-sample buffer can arrive up to 50 seconds late. VISS servers cap the buffer at 240 samples (Kuksa and VISSR). A larger buffer compresses better: with the Kuksa filter the 50 Hz drive keeps about 270 points with a 50-sample buffer and 65 with a 240-sample buffer, where 240 samples is under five seconds of data. Consumers with real-time needs should use a small buffer or an unfiltered subscription.

## Efficiency evidence

| Source | Signal | Epsilon | Result |
|---|---|---|---|
| Geotab curve README | Speed | 4 km/h | 1,116 points to 148 (over 85 percent reduction) |
| Geotab curve README | GPS | perpendicular | 625 points to 23 (over 95 percent reduction) |
| Bosch/ETAS, Eclipse SDV Fleet Blueprint, 2024 (reported in the IETF draft) | Speed, ~1 Hz delivery route | 3.8 km/h (FMD) | about 76 percent reduction, "retaining the critical changes and trend of the data" |
| Kuksa databroker VISS `curvelog` (Guild, 2026) | Speed, 472 samples at 1 Hz, same route as above | 3.8 km/h (FMD), `bufsize` 50 | 98 points, 79 percent reduction, worst error 3.8 km/h, full 0.07 to 90.7 km/h range preserved |
| Kuksa databroker VISS `curvelog` (Guild, 2026) | Speed, 50 Hz, 4.5-minute drive (RemotiveLabs, CC-BY 4.0) | 3.8 km/h (FMD), `bufsize` 240 | 13,520 samples to 65 points (99.5 percent), worst error 3.6 km/h; VISS JSON on the wire 2.6 MB to 12 KB |
| Same algorithm, offline (Guild, 2026) | 7 FMD signals decoded from SAE J1939 on a 2014 Kenworth T270, 4.2-hour drive ([Colorado State University](https://www.engr.colostate.edu/~jdaily/J1939/candata.html)): engine speed 50 Hz, road speed 10 Hz, oil pressure 2 Hz, coolant temperature, battery voltage, fuel level and air temperature 1 Hz | FMD value per signal, `bufsize` 240 | 997,664 samples to 4,517 points (99.5 percent, 221 times fewer). Engine speed 755,872 to 3,262; road speed 151,174 to 704; coolant temperature 15,118 to 68 |
| Geotab/Mecanica white paper, 2022 | Speed and position vs. 100 Hz RTK logger | production settings | curve-based logging "most efficient" and comparable to the reference logger |

The spread is the point: reduction depends on how much actually happens and how fast the source samples. A highway cruise compresses to almost nothing; stop-and-go delivery keeps more. A faster source costs almost nothing extra, because a cruise at 50 Hz still reduces to the same few points as at 1 Hz, so an OEM can sample fast at the edge without choosing a reporting rate in advance. Fixed-interval logging spends the same bandwidth whatever happens.

In the VISS filter, the 240-sample buffer cap also acts as a floor. Each full buffer sends at least one point, so a curve-logged stream is never silent for longer than `bufsize` divided by the sample rate. On the truck drive, the four slow 1 Hz signals all landed at 64 to 68 points, one point every four minutes, which is that floor. Those signals would compress further with a larger cap. Fewer points mean less cellular traffic, smaller ingestion and storage, and cheaper queries, and the saving compounds with bit-level compression downstream, since curve logging reduces points rather than bits per point.

## Threshold crossing is the event

The compression story understates the case. A kept point is, by definition, a moment when the signal stopped doing what a straight line predicted. That is also the definition of something a data consumer wants to know about.

- **Speed and position for trip reconstruction.** A vehicle at 100 km/h covers 28 m per second. A 30-second ping misses the corner, draws the route through a building and under-reports mileage, as the Geotab blog illustrates. Curve-logged GPS keeps the turn because the turn is the deviation; a fleet gets accurate routes and distance, an insurer gets the braking and cornering profile, with fewer records than the ping.
- **Harsh braking.** A braking event lasts one to two seconds. At 15-second reporting it disappears between samples; at 1 Hz fixed rate it may still be clipped. When the device samples at 1 Hz or faster and curve-logs with a 3.8 km/h epsilon, the moment braking starts, the point where it eases off and the stop are the points that cannot be interpolated away, so the record keeps the event's shape. Any downstream detector of harsh braking works on real data rather than on interpolation.
- **Coolant temperature excursion.** FMD suggests a 4 degree C epsilon with a periodic heartbeat. A warm engine at steady temperature produces heartbeat points only. The moment temperature climbs off its trend, points appear, and the slope of those points tells the maintenance provider whether it is a hill or a failing thermostat, before a fault code is set.
- **Battery state of charge and voltage.** A 1 percent epsilon on EV state of charge yields a discharge curve whose kept points fall exactly where consumption changes (grade, HVAC, fast charge). On 12 V systems, a 0.894 V epsilon with a 30-second heartbeat tracks the slow decline of an ageing battery over weeks. During the five-second cranking burst, a tighter tolerance applied only to that window preserves the voltage sawtooth that predicts starter failure while still shedding most of the 100 Hz samples.

The consumer's requirement is expressed in one number, in physical units they already understand, and the same number is what makes the stream cheap. There is no second-order loss of fidelity hidden in an aggregate, as there is with averaging or downsampling.

## How it fits the standards

- **VSS** names and types the signals (`Vehicle.Speed`, `Vehicle.Powertrain.TractionBattery.StateOfCharge.Current`), so epsilons attach to shared identifiers, not vendor fields.
- **VISS** (W3C VISSv2, now COVESA VISS v3.2) defines `curvelog` as a subscription filter with `maxerr` (the epsilon) and `bufsize`; any VISS client can request a curve-logged stream without a proprietary API. Support is optional in the spec, an argument for OEMs to implement it.
- **FMD** recommends "smart/curve logic" for continuous signals, links to the Geotab library, and carries a "Curve error threshold when applicable" column with the per-signal values used above. The heartbeat intervals mentioned above are FMD and Geotab practice; VISS `curvelog` does not define one yet, which is a natural addition to propose.
- **The IETF draft** argues that no single fixed sampling regime satisfies every consumer and positions curve logging with per-signal epsilons as the open answer.
- **Proposed VSS metadata** ([Data_Collection_Conventions_Assessment1.md](Data_Collection_Conventions_Assessment1.md)) would record `curve_epsilon`, `curve_algorithm` and min/max interval in signal catalogs, so the collection contract travels with the data model.

## Implementation options for an OEM

1. **Edge library in the telematics unit or zonal controller.** Vendor the Rust crate from github.com/Geotab/curve (MPL-2.0, embedded-friendly) and run it per signal with FMD epsilons. This is how GO devices work, and a Bosch/ETAS contribution prototyped it in the Eclipse SDV Fleet Management Blueprint (PR #48, not merged).
2. **Databroker filter.** Apply curve logging at the in-vehicle signal broker so every subscriber receives a compressed stream. The Kuksa databroker branch above implements the VISS `curvelog` filter natively in Rust under Apache-2.0, with unit tests on the error bound and integration tests on 1 Hz and 50 Hz datasets; COVESA's VISSR reference server has a Go implementation. OEMs can therefore choose MPL-2.0 code from Geotab or Apache-2.0 code from Kuksa once it is merged.
3. **Cloud-side thinning.** Workable for existing full-rate pipelines, but it forfeits the bandwidth saving.

In every case epsilon should be configurable per signal and per campaign, with a heartbeat interval so consumers can tell "nothing changed" from "no data". Over VISS today, the buffer cap provides a coarse version of this (at most `bufsize` samples between points).

## Conclusion

Curve logging lets an OEM move fewer bytes and store less, and the evidence is public and reproducible. The stronger reason to adopt it is that the bytes it moves are the ones that carry meaning: the brake, the turn, the temperature climb, the charge dip. The method is open source (MPL-2.0, with an Apache-2.0 implementation proposed for Kuksa), specified in VISS, recommended by FMD, and running in production at fleet scale. For an OEM building connected services for fleets, insurers and maintenance partners, it is the rare choice that lowers cost and raises product quality at the same time.
