# OrangeFox R12 (fox_12.1) for the Galaxy Note9 (N960F / N960N, crownlte) - Exynos 9810

OrangeFox recovery with zip64 support (flashes ROM zips larger than 4 GB).

## Kernel

`prebuilt/F` (N960F) and `prebuilt/N` (N960N): DS-ACK V1.15 kernel,
permissive (recovery only; the ROM keeps its own kernel).

## Build

Run the "Build OrangeFox crownlte" workflow in GitHub Actions. It syncs OrangeFox 12.1,
builds `recoveryimage`, repacks it into the Samsung 9810 format with
`ofox_repack.py` (DTBH in the dt slot + SEANDROIDENFORCE) and publishes to the
`builds` branch:

- `OrangeFox-crownlte.zip` - flash from any TWRP/OrangeFox; picks the F or N image
  from the bootloader name and checks it before and after flashing.
- `OrangeFox-crownlte-F.tar` / `OrangeFox-crownlte-N.tar` - Odin (AP).
