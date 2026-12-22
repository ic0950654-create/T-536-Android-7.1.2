# SM-T536 Android 10 HAL service launch and legacy-wrapper audit

Date: 2026-12-22

## Scope

Read-only inspection of the LineageOS 17.1 branch of
LineageOS/android_hardware_interfaces. This examines how selected Android 10
HIDL services are actually launched and how their default passthrough
implementations connect to legacy hardware modules.

This is generic Android 10 build-system evidence, not proof that AVG5 blobs
satisfy the interfaces. No target init service, manifest fragment, SELinux
rule or product package was created or enabled.

## Verified source findings

### Graphics allocator 2.0

The branch contains:
- `graphics/allocator/2.0/default/service.cpp`, which starts
  `defaultPassthroughServiceImplementation<IAllocator>(4)`.
- `passthrough.cpp`, whose `HIDL_FETCH_IAllocator` calls
  `GrallocLoader::load()`.
- The service init file starts
  `/vendor/bin/hw/android.hardware.graphics.allocator@2.0-service`,
  registers the interface instance
  `android.hardware.graphics.allocator@2.0::IAllocator default`,
  and restarts SurfaceFlinger on service restart.
- The build definition creates both the passthrough implementation library
  and the service binary.

Implication: the generic service is a bridge to a legacy gralloc module loader;
it is not itself a replacement gralloc driver. The target must provide a
loadable and compatible gralloc module plus matching buffer-handle/mapper
behavior.

### Composer 2.1

The branch contains:
- `service.cpp`, which starts a passthrough HIDL service and initializes
  `/dev/vndbinder`.
- `passthrough.cpp`, whose `HIDL_FETCH_IComposer` calls
  `HwcLoader::load()`.
- The build definition links `libhwc2on1adapter` and
  `libhwc2onfbadapter` into the passthrough implementation library.
- The init service runs in the HAL class and writes its PID to the
  system-background cpuset tasks file.

Implication: Android 10's reference composer wrapper has adapter libraries
available, but their presence alone does not establish that the T536 HWC
module is HWC1, that the adapter can load it, or that display fences,
vsync, framebuffer and buffer handles work. The target HWC module API and
runtime behavior must be identified first.

### Sensors 1.0

The branch's `Sensors.cpp` shows that the generic HIDL wrapper:
- Uses `hw_get_module(SENSORS_HARDWARE_MODULE_ID, ...)` unless a multihal
  configuration file is present.
- Opens the legacy device with `sensors_open_1()`.
- Requires the legacy device API version to be at least
  `SENSORS_DEVICE_API_VERSION_1_3`.
- Converts the legacy sensor list and events to HIDL types.
- The service binary starts with a two-thread HIDL pool; its init service
  runs as system and includes wakelock-related groups/capability.

Implication: a generic Android 10 Sensors 1.0 service cannot simply wrap any
old sensors blob. The exact AVG5 sensors device API version must be read from
the module metadata or source/binary analysis. If it is below 1.3, this
default wrapper is not a valid drop-in path. If it is 1.3 or later, that is
still only an API prerequisite, not proof of sensor correctness.

### Audio interface layout

The LineageOS 17.1 hardware-interfaces audio README separates:
- HIDL audio API definitions by version (including 5.0),
- shared implementation code,
- a core default implementation that wraps the legacy audio HAL API,
- and separate effect-HAL implementation code.

Implication: the existence of audio HIDL 5.0 definitions does not mean an
existing legacy `audio.primary` binary is automatically an audio HIDL 5.0
service. The matching default wrapper implementation, required legacy audio
module API level, effects path, policy configuration and module dependencies
must be checked. The exact AVG5 audio module interface is still unresolved.

## Target-specific next checks

Priority order:
1. Inspect the exact AVG5 `gralloc.*.so`, `hwcomposer.*.so`,
   `audio.primary.*.so`, and `sensors.*.so` module metadata and exports.
2. Determine legacy HAL device API versions, not just ELF class or SONAME.
3. Confirm whether the gralloc module can be loaded by the Android 10
   allocator passthrough and whether its buffer handles match the selected
   mapper path.
4. Determine HWC API generation and test whether the HWC2-on-1 adapter is
   applicable; do not assume the adapter is automatically selected.
5. Verify the sensor module reports at least legacy device API 1.3 before
   considering the stock Sensors 1.0 passthrough wrapper.
6. Inspect the Android 10 audio core default wrapper requirements against
   the exact AVG5 audio module; do not invent an audio service or init rc.
7. Only after the implementation is selected, add the matching VINTF
   declaration, init service, SELinux permissions and package dependencies.

## Evidence limitations

- The exact AVG5 vendor payload is not present as a locally inspected
  approved blob set; the retained system-image audit contains ELF inventory
  and dependency metadata, not all legacy HAL structure/version fields.
- No runtime service registration or hardware test was performed.
- The target Android 10 source checkout is not synced/pinned locally.
- No active device tree or VINTF manifest was changed.

## Result

This stage clarifies that Android 10 HIDL service launchers are wrappers
around legacy modules for some subsystems, not magic compatibility layers.
Graphics allocator, composer, sensors and audio all require matching legacy
module contracts. The sensors wrapper's explicit minimum legacy device API
1.3 is a concrete test gate. Target compatibility remains unproven.
