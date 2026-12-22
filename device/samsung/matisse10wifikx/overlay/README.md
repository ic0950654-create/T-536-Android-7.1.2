# SM-T536 Android 10 resource overlay — preparation only

Status: **INACTIVE TEMPLATE — NOT WIRED INTO A PRODUCT BUILD.**

The user's confirmed navigation preference is a persistent on-screen three-button
Back / Home / Overview bar. Android 10 AOSP resource definitions were checked
against the `android-10.0.0_r33` framework source:

- `config_showNavigationBar = true` requests a software navigation bar.
- `config_navBarInteractionMode = 0` selects three-button navigation
  (Back, Home, Overview); value 1 is two-button and value 2 is gestural.

An inactive example is stored at:

`frameworks/base/core/res/res/values/config.xml.template`

Before activation, rename it to `config.xml` only as part of a reviewed
Android 10 overlay integration, add the overlay path to the final device
configuration, and build-check resource resolution. Do not activate this
template by itself: the product configuration is intentionally incomplete.

Portrait-first / phone-like presentation remains a UX preference, not a
permission to force every application into portrait. Do not globally lock
orientation or guess display density, panel dimensions, navigation-bar
dimensions, or other display resources without exact panel/framework evidence.

No overlay is currently active; no product makefile was changed and no build,
flash, or device operation was performed.
