# AnimalSenseOS — MVP Plan and Launch Strategy

**Document version:** v0.1 (2026-05-11)
**Author:** Ritesh Anand (Ritzy Lab) with Claude
**Status:** Draft for execution

---

## 1. Executive Summary

AnimalSenseOS is an open-source (Apache 2.0), field-deployable, multi-modal sensor pipeline framework for animal-augmented environmental and biological sensing. It is built on EmbedIQ, sits alongside Ritzy Lab's existing sensor-pipeline tooling, and treats the animal as a *sensor for external phenomena* rather than a subject of study.

MVP-1 is a behavior-only disaster-precursor sensing reference application using a pet or farm animal. It is buildable in 6 to 8 weeks of focused work. MVP-2 adds chemical and physiological channels and a second reference application. The launch is timed as the second public showcase of EmbedIQ, following EmbedIQ's own primary launch example (factory automation).

The strategic role of this project is twofold: it is a research-enabler platform open to the community, and it is a credibility showcase for Ritzy Lab's capability across embedded firmware, sensor pipelines, AI/ML, and open-source delivery.

---

## 2. Project Vision

**One-sentence thesis:** Animals are evolution's best sensors for many things humans cannot yet detect — disease, geophysical precursors, environmental change — and the missing layer is a shared, open, multi-modal pipeline that turns those biological signals into reusable digital data.

**Positioning:** AnimalSenseOS is to animal-augmented sensing what Ritzy Lab's sensor calibration pipeline is to industrial sensors — the substrate, not the product. The framework is use-case-agnostic; the same pipeline supports disaster-precursor sensing, veterinary diagnostics, conservation, and agricultural pest detection. What changes per use case is the sensor mix and the ML model, not the pipeline.

**Why open source:** Three reasons. First, every closed competitor in this space (Dognosis, SpotitEarly, Owlstone) is proprietary, leaving the substrate layer wide open. Second, this is the natural Ritzy Lab posture — EmbedIQ is Apache 2.0, AnimalSenseOS inherits that license and audience. Third, the research community (academics, conservationists, vets) cannot easily adopt closed stacks; open source is how this category will grow.

**What we explicitly are not:** We are not building a disease-screening product. We are not promising disaster prediction. We are not competing with Dognosis or SpotitEarly. We are building the platform that makes those questions cheaper and easier to study rigorously.

---

## 3. Why Now (Market Context)

The competitive landscape (web-verified May 2026) sits in three buckets:

**Closed proprietary product players in human disease detection.** Dognosis (Bangalore, $1.3M raised, patented "DogSense" BCI for dogs, JCO Phase-2 paper on cancer detection), SpotitEarly (Israel/US, $20.3M raised, Hackensack Meridian partnership, US launch 2026), and Owlstone Medical (UK, $27M Series E first close Jan 2025, $49.1M ARPA-H POSEIDON award Oct 2025 for at-home synthetic-sensor MCED).

**Academic and satellite-tracking research.** ICARUS at Max Planck (Wikelski) is tracking 100,000+ animals via satellite — first ICARUS 2.0 satellite launched Nov 2025, six planned by 2027 — with published findings on Italian livestock pre-earthquake restlessness, L'Aquila toads ceasing spawning, and Sumatra elephants moving before the 2004 tsunami. ICARUS uses simple GPS plus accelerometer tags, not a ground-level multi-modal sensor pipeline.

**Open-source animal behavior lab tools.** DeepLabCut, AlphaTracker, ezTrack, PyRAT, MARS, LabGym, ToxTrac, SIPEC, Live Mouse Tracker. Every one of these is computer-vision / pose-estimation, built for inside-the-lab rodent neuroscience. None are field-deployable, multi-modal beyond video, or frame the animal as a sensor for external phenomena.

The gap is precisely the white space AnimalSenseOS occupies: ground-level, multi-modal, field-deployable, pipeline-oriented, animal-as-sensor framing. No incumbent.

---

## 4. MVP-1 — Behavior-Based Disaster-Precursor Sensing

### 4.1 Goal

Demonstrate end-to-end the AnimalSenseOS pipeline by instrumenting a pet or farm animal, capturing time-aligned behavioral data alongside paired environmental ground-truth data, and shipping a reproducible reference experiment showing detection of unusual animal behavior correlated with verified low-magnitude seismic activity or storm events.

The framing is explicit and defensible: we demonstrate that the platform works, not that disasters can be predicted. The output is a research enabler, not a forecasting product.

### 4.2 Scope

- One animal pack (worn on collar or harness) for behavioral capture
- One site pack (fixed installation) for environmental ground truth
- EmbedIQ-based firmware on both
- Python SDK for ingestion, calibration, time-alignment, fusion
- One ML reference notebook: anomaly detection in animal motion baseline
- One published reference experiment with one collaborator
- Apache 2.0 GitHub repo, landing page, technical blog post

### 4.3 Hardware bill of materials

**Animal-worn pack** (target unit cost roughly $40–70):

- MCU: ESP32-S3 (EmbedIQ-supported)
- IMU: 6-axis (e.g., LSM6DSV) for motion, orientation, activity
- Microphone: digital MEMS (e.g., ICS-43434) for vocalization and ambient audio
- Optional: GPS module (u-blox NEO-M9N) for movement-range studies
- Battery: 1000–2000 mAh LiPo with battery-management IC
- Connectivity: Wi-Fi (primary), BLE (configuration), optional LoRa for field range
- Enclosure: 3D-printed collar/harness mount, IP54-rated for outdoor use

**Site pack** (target unit cost roughly $80–150):

- Gateway: ESP32-S3 or Raspberry Pi Zero 2W
- Seismic: low-cost geophone (SM-24) with high-resolution ADC (ADS1256), or a Raspberry Shake module if budget allows
- Environmental: BME280 (pressure, temperature, humidity)
- Magnetometer: MMC5983MA (for the optional electromagnetic-precursor research angle)
- Ambient audio: measurement-grade MEMS mic
- Optional: USB UVC camera or Raspberry Pi Camera Module for behavioral video
- Power: wall plus battery backup, optional solar for remote deployment

**Why this BOM is right:** Every part is off-the-shelf, has a known supply, and can be reproduced by anyone reading the repo. No custom silicon. No exotic sensors. The hardware story is "EmbedIQ + commodity parts," which is exactly the showcase you want.

### 4.4 Software and firmware architecture

Four layers, mapping cleanly onto your sensor-pipeline framing:

**Layer 1 — Firmware (on-device, EmbedIQ):** Sensor driver abstraction, hardware time-sync across modalities, per-sensor on-device calibration (drift, baseline), local ring-buffer storage, MQTT/HTTP egress with backpressure handling.

**Layer 2 — Ingestion service:** Receives streams from animal and site packs, stores into a time-series database (InfluxDB or TimescaleDB are the obvious choices), tags by deployment session.

**Layer 3 — Calibration and fusion pipeline (Python):** Per-animal baseline learning, per-site environmental baseline, time-alignment, multi-modal dataframe builder, fusion primitives for joining behavioral + environmental streams.

**Layer 4 — ML interface:** Plug-in model interface with one reference model (anomaly detection on multi-modal time-series). Researchers can swap in their own models without touching the pipeline.

The whole thing ships as a monorepo: firmware in `embedded/`, hardware schematics + BOM in `hardware/`, Python SDK in `python/`, reference notebooks in `notebooks/`, docs in `docs/`.

### 4.5 Reference application and success criteria

**Reference experiment:** Deploy one animal pack on a pet dog (your own dog, if available — fastest path) and one site pack at the same household. Run for 4–8 weeks. Cross-reference any detected anomalies in the dog's motion baseline against USGS-published low-magnitude seismic events in the area and against weather data (NOAA / Weather Underground).

**Success criteria for MVP-1 launch:**

- A working data-collection deployment for at least 4 weeks
- One reproducible Jupyter notebook in the public repo that walks from raw sensor stream to anomaly events
- At least one detected anomaly correlated with a verified external event (seismic or storm)
- One peer-reviewed-style write-up of the pipeline (blog post format is fine; this is not a paper)
- Endorsement quote from one named academic partner

We are explicitly *not* trying to prove animals predict earthquakes. We are proving the platform works and producing a dataset that lets the question be studied rigorously by others.

### 4.6 MVP-1 timeline (6–8 weeks of focused work)

- **Week 0** — repo setup, license, landing page, architecture diagram, partner outreach starts (parallel)
- **Weeks 1–2** — hardware BOM finalized, parts ordered, firmware skeleton on EmbedIQ
- **Weeks 3–4** — full firmware ingestion + egress working, ingestion service running, first end-to-end data flowing
- **Weeks 5–6** — Python SDK + calibration pipeline + reference ML notebook
- **Week 7** — deployment in field (your home, or a partner site if secured), data collection begins
- **Week 8 and beyond** — data collection continues in background; in parallel, write the launch blog post and refine docs
- **Launch trigger** — when EmbedIQ has been public for 2–4 weeks and the data collection has produced at least one credible event detection

---

## 5. MVP-2 — Adding Channels and a Second Use Case

MVP-2 expands the platform along two axes after MVP-1 is public and has community traction.

**New sensor channels:**

- Chemical / VOC array (e.g., BME688 or SGP41) — adds the breath / scent dimension without going near Dognosis's BCI patent
- Physiological wearable (PPG / heart-rate, body temperature) — captures stress and arousal signals
- Optional EEG header on the animal pack — designed in as a header but not populated by default, to leave room for future BCI work while keeping the v0 kit IP-clear

**Second reference application — choose one based on partner availability:**

- *Conservation track:* Field-deployable site pack used by a conservation NGO for detection-dog quantification in anti-poaching operations
- *Veterinary track:* In-clinic deployment for early-disease screening in dogs and cats (no FDA pathway, vet-only labeling)

MVP-2 timing target: roughly 3 to 4 months after MVP-1 public launch, dependent on which partner relationship comes together first.

---

## 6. Future Phases (V3 and Beyond)

Sketched lightly, not committed:

**V3 — Multi-animal architecture.** Extend the platform to insect cohort deployments (locust antennae for VOC detection, drawing from the 2022 cyborg-locust cancer-cell paper and the bioRxiv 2025 endometriosis sensor work). Demonstrates the "any animal" generalization claim.

**V4 — Hosted analytics tier.** Optional managed cloud service for groups that don't want to self-host. Revenue line for Ritzy Lab without closing the source.

**V5 — Pre-built model zoo.** Trained reference models for common use cases that researchers can fine-tune. Becomes a Hugging Face-style hub for animal-augmented sensing.

---

## 7. The Story / Launch Narrative

**Title direction:** "AnimalSenseOS — the open platform for animal-augmented sensing." Plain, descriptive, search-friendly.

**The hook (your founder narrative):** In 2017, while at Kaiser Permanente, you proposed capturing and patenting breath data for future AI analysis. The technology wasn't ready. Nine years later, the breath-diagnostics market exists, the sensor side has matured, and the AI substrate is here. But the *open platform layer* underneath is still missing. AnimalSenseOS is that layer.

**The thesis in one paragraph:** Animals are the best sensors evolution has produced for many things we cannot yet detect — diseases, geophysical precursors, environmental change. The closed commercial players are racing to build proprietary disease screeners. The academic players are tracking animals from space. Nobody is building the ground-level, multi-modal, open-source pipeline that turns animal biology into reusable digital signal. We are.

**The relationship to EmbedIQ:** This is the second showcase application of EmbedIQ, following the factory automation example that launches with EmbedIQ itself. Where factory automation demonstrates EmbedIQ's industrial relevance, AnimalSenseOS demonstrates its scientific and humanitarian breadth. Both projects are Apache 2.0, both use the same firmware substrate, both ship with reference hardware. The pairing makes EmbedIQ's positioning clear: this is a framework that scales from factories to wildlife.

**The honest framing:** AnimalSenseOS is a research enabler, not a forecasting product. We don't claim animals predict earthquakes. We claim that if you want to study whether they do, this is the best open tool to do it.

**Audience-specific cuts of the same story:**

- *For technical / GitHub audience:* lead with architecture, BOM, and the EmbedIQ tie-in
- *For research / academic audience:* lead with the gap (no field-deployable multi-modal pipeline) and the partner endorsement
- *For media / general audience:* lead with the founder narrative and the disaster-precursor reference experiment

---

## 8. Partner Candidates — California Researchers

Six candidates with verified current affiliations (as of May 2026). For each: who they are, why they fit, and a recommended outreach angle. Validate availability before cold-outreach.

**1. Daniel Blumstein — UCLA, Ecology & Evolutionary Biology + Institute of the Environment and Sustainability**
World-leading researcher on animal alarm calls and antipredator behavior; long-running marmot fieldwork at Rocky Mountain Biological Laboratory; multiple 2025 publications on heritability of alarm-calling. Direct fit for the "animal behavior signals an external threat" thesis at the heart of MVP-1.
*Angle:* "Open-source pipeline for studying alarm-call and pre-event behavior in field conditions — would love your input on the reference experiment design."

**2. Richard Allen — UC Berkeley, Director of the Berkeley Seismological Laboratory**
Architect of ShakeAlert, the US West Coast earthquake early warning system; Android Earthquake Alerting System was named a 2025 PhysicsWorld "Top 10 Breakthrough." Owns the seismic ground-truth side of the disaster-precursor question.
*Angle:* "We're building an open-source platform that combines verified seismic data (your domain) with animal behavioral data (a complementary signal). Would your group be interested in feeding into the reference dataset?"

**3. Pietro Perona — Caltech, Director of the Computational Vision Group**
Builds CV systems for analyzing animal behavior in collaboration with David Anderson, Markus Meister, and Michael Dickinson. Direct overlap with the video channel of AnimalSenseOS.
*Angle:* "We're shipping an open pipeline that includes a video-behavior module. Would your group consider AnimalSenseOS as a deployment target for field versions of your CV models?"

**4. Lucia Jacobs — UC Berkeley, Department of Psychology, Jacobs Lab of Cognitive Biology**
Cognitive biology, spatial olfaction, animal cognition; runs the "PROUST" hypothesis on olfactory navigation. Strong fit for the future scent/VOC channel and for academic credibility around the animal-cognition framing.
*Angle:* "We're building toward an open scent-cognition research platform. Your work on spatial olfaction is exactly the kind of question we want this pipeline to enable."

**5. Joseph Garner — Stanford School of Medicine, Department of Comparative Medicine**
Animal welfare and behavioral research; studies risk factors in lab animals; useful for the veterinary direction of MVP-2 and for credibility around responsible animal-research practice.
*Angle:* "We're building open infrastructure for animal-augmented sensing. Animal welfare and ethical framing are central to our positioning, and we'd value an advisor with your background as we design the pet/farm-animal deployment protocol."

**6. Lynne A. Isbell — UC Davis, Department of Anthropology**
Primate behavior and ecology, with significant work on predation and predator-detection theory. Adjacent to the disaster-precursor question via her predator-detection framework.
*Angle:* "Your predator-detection theoretical work touches the question we're trying to enable empirical study of in non-primate species. Would you advise on the framing for our reference experiment?"

**Two backup candidates worth knowing:**

- *Lauren O'Connell — Stanford,* neural mechanisms of social behavior and environmental adaptation. Relevant if the project pivots toward neuroethology.
- *UC Davis Animal Behavior Graduate Group as an institution* — has many active faculty; a group-level partnership conversation may yield a graduate-student-led pilot deployment, which is the cheapest way to get academic validation.

**Outreach sequencing recommendation:** Start with Blumstein and Allen. Blumstein gives behavioral-science credibility; Allen gives the seismic ground-truth half. If either signs as an advisor, the other names become much warmer for the second wave of outreach.

---

## 9. Website and Launch Plan

**Domain:** `animalsenseos.dev` (recommended; mirrors EmbedIQ's `.dev` if applicable) or `animalsenseos.org`. As a fallback, `ritzylab.com/animalsenseos`.

**Pages (single-page first, multi-page later):**

- Hero — one-sentence thesis, GitHub link, 30-second video of an animal-pack in operation
- Why this exists — the gap and the founder narrative (condensed)
- Architecture diagram — visible immediately, four-layer pipeline
- Reference kit — BOM with prices, build photos
- Get started — installation instructions, "your first deployment in an hour"
- Reference experiment — link to the published notebook and blog post
- Community — GitHub Discussions link, contact for academic partnerships
- About — Ritzy Lab + EmbedIQ relationship, license, contributors

**Visual identity:** Inherit Ritzy Lab brand identity per `BRAND_IDENTITY.md` — deep teal `#10303B` headlines on light off-white `#FAF9F5` background, cyan `#36BBDE` accents, Nunito + JetBrains Mono. Do *not* use a dark theme.

**Launch sequence:**

- *EmbedIQ launch day:* AnimalSenseOS not yet public. EmbedIQ ships with its primary factory-automation example.
- *EmbedIQ launch + 2 weeks:* AnimalSenseOS landing page goes live with "coming soon" plus GitHub link to the in-progress repo.
- *EmbedIQ launch + 3 to 4 weeks:* AnimalSenseOS v0 launch. Public GitHub release, blog post on Ritzy Lab, LinkedIn announcement under Ritesh's voice, ship one specific data artifact (the reference experiment notebook).
- *EmbedIQ launch + 6 to 8 weeks:* First academic partner endorsement published; first community-contributed deployment if any; press outreach to a tech outlet (TechCrunch, Hackaday) with the angle "open platform for animal-augmented sensing — what closed players are building, but open."

---

## 10. Concrete Order of Execution

Here is the ordered list of things to do, mapped to the question you asked ("in what order do we need to achieve"):

**Phase 0 — Foundation and partner outreach (parallel, starts immediately):**

1. Lock the project name and domain
2. Set up the GitHub repo with LICENSE (Apache 2.0), README, CONTRIBUTING, architecture diagram
3. Draft the cold-outreach email template
4. Send outreach emails to Blumstein and Allen (Wave 1). Wait for responses before Wave 2.
5. Start the landing page in parallel with the repo

**Phase 1 — Hardware and firmware (weeks 1–4):**

6. Finalize the hardware BOM, place orders
7. Build the firmware skeleton on EmbedIQ for both animal and site packs
8. Get first end-to-end data flowing from one sensor to one storage backend

**Phase 2 — Software pipeline and SDK (weeks 5–6):**

9. Ingestion service + time-series database
10. Python SDK + calibration pipeline + reference ML notebook

**Phase 3 — Deployment and data collection (weeks 7+):**

11. Field deployment (your home, or partner site)
12. Continuous data collection for at least 4 weeks

**Phase 4 — Launch (triggered by EmbedIQ launch + 2 to 4 weeks):**

13. Landing page goes live
14. Blog post published
15. GitHub repo made public
16. LinkedIn announcement and press outreach

---

## 11. Risks and Open Questions

**Risks:**

- *Dognosis BCI patent.* Not immediately blocking for MVP-1 (no EEG channel). Becomes relevant for MVP-2 if EEG is included. Mitigation: have a patent attorney review their public filings before MVP-2 design begins.
- *Animal welfare framing.* MVP-1 uses a pet or farm animal with non-invasive sensing — low ethical risk. Need to publish a brief welfare statement on the website. Joseph Garner endorsement would help.
- *No academic partner secured before launch.* Mitigation: launch the framework publicly even without a partner endorsement; partner endorsement can be the second-week story.
- *Disaster-prediction overclaim risk.* Strict editorial discipline: every public statement frames AnimalSenseOS as a research enabler, never as a predictor. Pre-flag this in the README.
- *EmbedIQ launch slips.* AnimalSenseOS launch is tied to EmbedIQ. If EmbedIQ slips, this slips too. Keep the build going in the background regardless.

**Open questions to resolve:**

- What is your existing dog / pet situation, or do you have access to a farm/livestock site for deployment? (Affects timeline.)
- Are you comfortable being the first deployment subject — i.e., a Ritzy Lab employee dog, or your own pet? (Cheapest start.)
- Open or scoped contributor model — fully open from Day 0, or commit-by-invite for the first month while the architecture stabilizes?
- Trademark — should `AnimalSenseOS` be trademark-registered under Ritzy Lab? Worth $300 of legal review.

---

## 12. What I Need From You Next

Three short answers to keep momentum:

1. **Project name and domain — confirm `AnimalSenseOS` and pick `.dev` vs `.org`.** (One-line answer.)
2. **Animal access for MVP-1 deployment — own pet, friend's pet, or do we need to source via Phase 0 outreach?** (One sentence.)
3. **Cold-outreach email — do you want me to draft the email template for Blumstein and Allen?** (Yes/no; if yes, I'll write it.)

Once these three are settled, Phase 0 work can begin and the build clock starts.

---

*This document will be versioned in the project repo once it exists. v0.1 is the strategy spike; v0.2 will incorporate your edits and decisions on the open questions above.*
