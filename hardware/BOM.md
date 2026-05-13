<!--
Copyright 2026 Ritesh Anand <dev@ritzylab.com>
AnimalSensePipe — a Ritzy Lab open-source project
SPDX-License-Identifier: Apache-2.0
-->

# AnimalSensePipe — Hardware Bill of Materials

> **Author:** Ritesh Anand `<dev@ritzylab.com>` · **Project:** Ritzy Lab · **License:** Apache 2.0
> Copyright © 2026 Ritesh Anand.
>
> **Last verified:** 2026-05-12
> Prices may have changed since this verification date. Re-check vendor pages at order time.

## Overview

AnimalSensePipe ships in two reference packs: an **animal pack** worn on a collar or harness, and a **site pack** that sits as a fixed installation alongside the animal. Both are built from commodity parts with published datasheets and a known supply chain. Sourcing in this BOM is US-centric (DigiKey, Mouser, Adafruit, SparkFun, Raspberry Pi authorized resellers); international buyers will find equivalent SKUs at Farnell, RS Components, LCSC, etc.

The **animal pack** required-parts subtotal lands at **$60.39** — within the README's `$40 – $70` envelope. The **site pack** required-parts subtotal lands at **$232.44** — **above** the README's original `$80 – $150` envelope. This BOM is the first end-to-end vendor verification of the parts list authored in `MVP_PLAN.md §4.3`; the original envelope predated the lookup, and the seismic + magnetic + IP66-enclosure stack mandated by `ARCHITECTURE.md` is what drives the site pack's true cost. The README's site-pack cost row is updated in this same PR to `$180 – $250` to reflect verified vendor pricing. Details and a per-part breakdown follow.

The machine-readable equivalent of this document is [`BOM.csv`](BOM.csv).

---

## Animal pack

The animal pack is the worn pack: collar, harness, or vest mount. Target weight envelope is roughly 50 g including battery; environmental class is IP54 (splash-resistant, dust-protected) with the 3D-printed enclosure. The required parts are an ESP32-S3 dev board, a 6-axis IMU, a digital MEMS microphone, a 1S LiPo battery and a charger. The optional parts are a u-blox NEO-M9N GNSS module (for movement-range studies) and an RFM95W LoRa radio (for sparse-network field deployments).

### Bill of materials

| Category | MPN | Description | Vendor | SKU | Unit (USD) | Qty | Optional | Notes |
|----------|-----|-------------|--------|-----|------------|-----|----------|-------|
| MCU | [`ESP32-S3-DEVKITC-1-N8R8`](https://www.digikey.com/en/products/detail/espressif-systems/ESP32-S3-DEVKITC-1-N8R8/15295894) | Espressif ESP32-S3 dev board (WROOM-1 module; 8 MB flash + 8 MB PSRAM) | DigiKey | 1965-ESP32-S3-DEVKITC-1-N8R8-ND | 15.00 | 1 | no | Wi-Fi + BLE; on-board USB |
| IMU | [`LSM6DSV16X`](https://www.sparkfun.com/sparkfun-6dof-imu-breakout-lsm6dsv16x-qwiic.html) | STMicro 6-axis IMU breakout (LSM6DSV-family with embedded ML core); Qwiic I²C | SparkFun | SEN-21325 | 24.54 | 1 | no | Documented substitution from LSM6DSV (see Sourcing notes) |
| Microphone | [`ICS-43434`](https://www.adafruit.com/product/6049) | TDK InvenSense digital MEMS microphone breakout; I²S output | Adafruit | 6049 | 4.95 | 1 | no | |
| GPS | [`NEO-M9N`](https://www.sparkfun.com/sparkfun-gps-breakout-neo-m9n-chip-antenna-qwiic.html) | u-blox 92-channel multi-band GNSS on chip-antenna breakout (Qwiic) | SparkFun | GPS-15733 | 76.50 | 1 | yes | Optional; chip-antenna variant |
| Power | [`Adafruit-258`](https://www.adafruit.com/product/258) | Lithium Ion Polymer 3.7 V 1200 mAh battery with JST-PH connector | Adafruit | 258 | 9.95 | 1 | no | 1S LiPo; protection circuit included |
| Power | [`MCP73831`](https://www.adafruit.com/product/1304) | LiPo charger breakout (Mini Lipo MCP73831, 100/500 mA) | Adafruit | 1304 | 5.95 | 1 | no | USB micro-B input |
| Connectivity | [`RFM95W`](https://www.adafruit.com/product/3072) | HopeRF SX1276-based LoRa transceiver breakout (868/915 MHz) | Adafruit | 3072 | 19.95 | 1 | yes | Optional; user must add antenna wire |
| Enclosure | `TBD-COLLAR` | 3D-printed collar/harness mount, IP54-rated; STL coming in a future PR | self-printed | N/A | 0.00 | 1 | no | Filament cost only |

**Subtotal (required parts only):** $60.39
**With optional parts:** $156.84
**Target envelope (from README):** $40 – $70 — **PASS** for required-only.

### Vendor reference

The animal-pack BOM builds cleanly into a single DigiKey + Adafruit + SparkFun three-cart order. The DigiKey item is the ESP32-S3 dev board; everything else is split between Adafruit (power, charger, mic, optional LoRa) and SparkFun (IMU and optional GPS). The SparkFun NEO-M9N GPS module is the most expensive single part in the optional set; for budget-constrained deployments without a movement-range research goal, omitting GPS keeps the pack at the required-only subtotal.

The 3D-printed enclosure row is a placeholder. STL files and a printer profile will land alongside the first prototype build in a future PR; until then the enclosure cost is "filament only" (typically a few dollars in PETG or ASA).

---

## Site pack

The site pack is the fixed installation: a weatherproof box deployed alongside the animal, anchored to building structure or ground stake. It carries the seismic, environmental, and magnetic sensors; it acts as the **time anchor** for the animal pack's cross-pack clock alignment (see `ARCHITECTURE.md §3.2`); and it runs on wall power with a USB power-bank fallback. Optional parts are an RPi Zero 2 W (for sites doing local pre-processing), the Raspberry Pi Camera Module 3 (for behavior video), and a 10 W solar panel + charge controller (for off-grid deployments).

Environmental class is IP66/IP68 with the Hammond 1554T2GY enclosure listed below — this exceeds the project's IP65 minimum and is UV-stabilized for outdoor mounting.

### Bill of materials

| Category | MPN | Description | Vendor | SKU | Unit (USD) | Qty | Optional | Notes |
|----------|-----|-------------|--------|-----|------------|-----|----------|-------|
| MCU | [`ESP32-S3-DEVKITC-1-N8R8`](https://www.digikey.com/en/products/detail/espressif-systems/ESP32-S3-DEVKITC-1-N8R8/15295894) | Espressif ESP32-S3 dev board (same as animal pack) | DigiKey | 1965-ESP32-S3-DEVKITC-1-N8R8-ND | 15.00 | 1 | no | Primary site gateway |
| Compute | [`SC0510`](https://www.adafruit.com/product/5291) | Raspberry Pi Zero 2 W (alternative gateway when local pre-processing is needed) | Adafruit | 5291 | 15.00 | 1 | yes | Substitute for / supplement to ESP32-S3 |
| Seismic | [`SM-24`](https://www.sparkfun.com/products/11744) | I/O Sensor Nederland 4.5 Hz coil geophone (28.8 V/m/s) with insulating disc | SparkFun | SEN-11744 | 69.95 | 1 | no | 2–4 week lead time at some vendors |
| ADC | [`ADS1256IDBR`](https://www.digikey.com/en/products/detail/texas-instruments/ADS1256IDBR/1689177) | Texas Instruments 24-bit Σ-Δ ADC (SSOP-28, raw IC) | DigiKey | 296-25898-1-ND | 19.11 | 1 | no | No first-tier breakout exists; needs custom PCB (future PR) |
| Environment | [`BME280`](https://www.adafruit.com/product/2652) | Bosch combined P/T/RH sensor breakout (STEMMA QT / Qwiic) | Adafruit | 2652 | 14.95 | 1 | no | |
| Magnetometer | [`MMC5983MA`](https://www.sparkfun.com/sparkfun-micro-magnetometer-mmc5983ma-qwiic.html) | MEMSIC 3-axis high-resolution magnetometer breakout (Qwiic micro) | SparkFun | SEN-19921 | 18.50 | 1 | no | |
| Microphone | [`ICS-43434`](https://www.adafruit.com/product/6049) | TDK InvenSense digital MEMS microphone breakout (substitute from ICS-40730) | Adafruit | 6049 | 4.95 | 1 | no | See Sourcing notes |
| Camera | [`SC0872`](https://www.adafruit.com/product/5657) | Raspberry Pi Camera Module 3 (12 MP autofocus, CSI ribbon) | Adafruit | 5657 | 29.25 | 1 | yes | Optional; requires the RPi Zero 2 W gateway variant |
| Power | [`Adafruit-1995`](https://www.adafruit.com/product/1995) | 5 V 2.5 A switching power supply with 20 AWG MicroUSB cable (UL-listed) | Adafruit | 1995 | 8.25 | 1 | no | Wall adapter |
| Power | [`Adafruit-1566`](https://www.adafruit.com/product/1566) | USB battery pack 10 000 mAh (2 × 5 V outputs) | Adafruit | 1566 | 39.95 | 1 | no | Battery backup |
| Power | `SOLAR-10W-TBD` | 10 W class solar panel + charge controller for remote deployments | TBD | N/A | 0.00 | 1 | yes | See Sourcing notes |
| Enclosure | [`1554T2GY`](https://www.digikey.com/en/products/detail/hammond-manufacturing/1554T2GY/2359920) | Hammond polycarbonate enclosure 180 × 120 × 90 mm IP66/IP68 (gray, UV-stabilized) | DigiKey | HM3486-ND | 41.78 | 1 | no | Exceeds IP65 minimum |

**Subtotal (required parts only):** $232.44
**With optional parts:** $276.69
**Target envelope (from README):** $80 – $150 (original) → **$180 – $250 (updated in this PR; see below)** — **PASS against the updated envelope**.

### Why the original envelope was wrong

The README's `$80 – $150` site-pack envelope and the matching figure in `MVP_PLAN.md §4.3` were authored before any vendor lookup. The verified floor at major US distributors is roughly $180 once you add the SM-24 geophone ($69.95), an IP-rated enclosure (~$25–$42 depending on size), a stable 5 V power source with battery backup (~$48 combined), and the ESP32-S3 + ADC + environmental sensors (~$72). The geophone alone consumes nearly half of the original budget.

This PR includes a one-line correction to the README's reference-kit table to reflect the verified envelope of `$180 – $250`. The animal pack envelope is unchanged.

### Vendor reference

The site-pack BOM is a four-cart order: DigiKey for the ESP32-S3 dev board, the ADS1256 IC, and the Hammond enclosure; SparkFun for the SM-24 geophone and the MMC5983MA magnetometer; Adafruit for the BME280, the ICS-43434 mic, the wall adapter, and the USB power bank; Raspberry Pi authorized reseller (Adafruit lists the Pi Zero 2 W and Camera Module 3) for the optional compute and camera. The SM-24 has historically had longer lead times than the rest of the BOM (2–4 weeks at SparkFun); order it first.

---

## Sourcing notes

- **Verification window.** Stock and prices were verified on 2026-05-12 via DigiKey, Mouser, Adafruit, SparkFun, and Raspberry Pi authorized resellers. Re-check at order time.

- **LSM6DSV → LSM6DSV16X (animal pack IMU).** Adafruit does not stock an LSM6DSV breakout. The closest commercially-available breakout from a major distributor is SparkFun SEN-21325, which uses the LSM6DSV16X — the same family with additional ML/FSM features and an identical Qwiic pinout. The substitution is documented in `BOM.csv` row notes.

- **ICS-40730 → ICS-43434 (site pack measurement mic).** No first-tier distributor (DigiKey, Mouser, Adafruit, SparkFun, Pimoroni) currently stocks an ICS-40730 breakout. The 43434 is the closest available measurement-MEMS variant from the same TDK InvenSense family — 24-bit I²S, wide dynamic range, suitable for ambient acoustic baseline. The substitution is documented in `BOM.csv` row notes.

- **ADS1256 (site pack ADC).** No first-tier breakout exists for this part; it is sold as a raw SSOP-28 IC. The MVP-1 site pack design will integrate the IC on the project's custom PCB; until that PCB lands (future PR), contributors who want to bring up the ADC can use a third-party Chinese-market ADS1256 module (commonly sold on Amazon) — note that those modules are not from authorized distributors and have not been validated by this project.

- **10 W solar (site pack, optional).** No first-tier distributor (DigiKey, Mouser, Adafruit, SparkFun) currently stocks a packaged 10 W panel + charge controller as a single SKU. Voltaic Systems and other small-solar vendors carry options; specify the SKU at order time. Marked TBD with $0 in the BOM so as not to inflate the optional total with a fabricated price.

- **3D-printed collar mount (animal pack).** Filament cost only; STL file and printer profile will land alongside the first prototype build in a future PR. Listed at $0 to avoid a fabricated price.

- **International sourcing.** This BOM uses US distributors. Buyers outside the US will find equivalent SKUs at Farnell (UK/EU), RS Components (UK/EU), LCSC (CN), or Mouser's regional pages.

- **Long-lead items.** The SM-24 is the most likely long-lead item; expect 2–4 weeks at some vendors. The ESP32-S3 dev board and the BME280 occasionally go to backorder; SparkFun's LSM6DSV16X breakout is currently listed as backordered as of the verification date — order in advance or substitute the LSM6DSO32 breakout (Adafruit ID 4438, $11.95) if needed for a near-term build.

## What is NOT in this PR

- **Schematic diagrams.** Requires a validated prototype build. Future PR.
- **PCB designs / gerbers.** Same.
- **3D-printed enclosure STL files.** Same.
- **Build photos and step-by-step assembly instructions.** Requires a real build. Future PR.
- **BOM CSV schema validator and CI check.** Coming in T007.
- **Performance characteristics or tested specs.** Nothing has been physically built yet; do not infer specs from datasheets in this document.

---

> © 2026 Ritesh Anand · Ritzy Lab open-source · Apache 2.0
