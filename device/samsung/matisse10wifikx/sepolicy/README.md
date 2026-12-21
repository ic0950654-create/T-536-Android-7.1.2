# SM-T536 Android 10 SELinux policy — preparation only

No policy rules are active here yet.

Known evidence:
- AVG5 ramdisk has a prebuilt Android 6-era policy and context files.
- Stock DTB command line contains androidboot.selinux=disabled.
- Android 10 port must not blindly inherit that disabled setting.

Before writing policy:
1. Inventory exact Android 10 services and retained vendor daemons.
2. Identify device nodes, sysfs nodes, properties, sockets and file paths.
3. Assign types and service/property contexts from evidence.
4. Compile policy in the Android 10 build tree.
5. Validate enforcing-mode denials on a controlled test device.

Do not use permissive mode as a substitute for policy work. This directory is not a complete policy.
