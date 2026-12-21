# A7 Lite 8.7-inch Display Integration Audit

## Goal
Evaluate whether the 8.7-inch display assembly from a Samsung Galaxy Tab A7 Lite Wi-Fi (SM-T220) can be used with the SM-T536 mainboard while developing the Android 10 port.

This is a research-only investigation. No display has been connected, modified, powered, or installed.

## Confirmed SM-T220 display facts
- Device: Samsung Galaxy Tab A7 Lite Wi-Fi, model SM-T220.
- Display size: 8.7 inches.
- Resolution: 1340 x 800 (WXGA+), TFT LCD.
- Samsung service-part display assembly reference: GH81-20638A (grey); GH81-20639A is also listed for another color/assembly variant.
- The display assembly includes the touchscreen/digitizer as sold in service-part listings.
- Samsung's public product datasheet confirms the 8.7-inch TFT LCD and 1340 x 800 resolution.
- Third-party repair-part listings identify GH81-20638A as the SM-T220 display assembly. Confirm the exact flex/part marking on the donor unit before any design work.

## Interface evidence and limitations
- A third-party engineering request concerning the SM-T220 panel reports a 40-pin connector and MIPI DSI interface. This is not a verified manufacturer pinout or electrical datasheet; treat it as a lead only.
- MIPI DSI does not define a universal physical connector pinout. Matching the connector shape or lane count is insufficient.
- No authoritative SM-T220 panel datasheet, connector part number, full pinout, power rails, backlight requirements, DSI lane mapping, timing parameters, or touch-controller interface has yet been verified.
- No authoritative SM-T536 display connector pinout or complete panel electrical specification has yet been verified in this audit.
- The SM-T536 stock device tree describes its own 1280 x 800 display path. That does not establish compatibility with the SM-T220 panel.
- The SM-T536 and SM-T220 are different platforms. A panel swap cannot be assumed to work by changing Android display resolution alone.

## Preliminary compatibility assessment
**Direct plug-in compatibility: NOT ESTABLISHED; assume incompatible until proven otherwise.**

A custom adapter may be possible in principle only if the electrical interfaces and display controller capabilities can be matched. It may require:
1. Exact panel manufacturer/model identification from the donor LCD flex label.
2. Verified panel datasheet or trustworthy board-level pinout.
3. SM-T536 LCD connector pinout and schematic confirmation for the exact board revision.
4. Comparison of DSI lane count, lane mapping, clocking, pixel format, timing, reset, enable, bias/backlight rails, and grounding.
5. Touch digitizer controller identification, bus type, address, reset/interrupt wiring, and driver availability.
6. A purpose-built adapter/bridge only if the electrical design is feasible.
7. Bench testing by an experienced electronics technician using current-limited supplies and appropriate test equipment before connecting it to either tablet.

Do not connect the panel experimentally, splice flex cables, apply voltage to unknown pins, or remove the battery/display while powered. Lithium battery and fine-pitch display connectors can be damaged or create fire/electrical hazards. Any physical inspection or test should be done by an experienced adult/repair technician.

## Safer fallback options
- Keep the SM-T536 original display and build Android 10 for the stock hardware first.
- If the compact 8.7-inch form factor is the priority, consider using a complete working SM-T220 mainboard/display assembly, rather than trying to adapt its panel to the SM-T536.
- Another possibility is a standalone HDMI/DSI controller solution, but only after the exact LCD panel model and supported controller board are identified. Do not buy a generic controller based only on screen size or resolution.

## Next research tasks
1. Obtain clear photos of the SM-T220 LCD flex label and connector (without removing or bending the panel).
2. Identify the exact LCD panel maker/model and any printed panel code.
3. Search for a reliable panel datasheet and connector pinout.
4. Identify the exact SM-T536 display connector and panel from its stock hardware documentation or board-level service data.
5. Compare the electrical interfaces before deciding whether an adapter can be designed.

## Sources
- Samsung Galaxy Tab A7 Lite Wi-Fi official datasheet: https://image-us.samsung.com/SamsungUS/samsungbusiness/pdfs/datasheet/Galaxy_Tab_A7_Lite_Datasheet_Wifi.pdf
- SM-T220 display service-part reference GH81-20638A: https://repairparts.ch/en/products/samsung-galaxy-tab-a7-lite-display-grey-gh81-20638a/
- Third-party report suggesting MIPI DSI / 40-pin for SM-T220 (unverified lead only): https://www.freelancer.co.uk/projects/electrical-engineering/help-find-pinouts-electrical-specs
- Samsung SM-T536 support specifications: https://www.samsung.com/sec/support/model/SM-T536NZWAKOO/

## Status
Research started. Panel identity is known at service-part level, but exact panel model, pinout, power requirements, and SM-T536-side connector mapping remain unresolved. No compatibility claim and no build/installation claim is made.
