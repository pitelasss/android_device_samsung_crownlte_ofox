# OrangeFox R12 (fox_12.1) for the Galaxy Note9 (N960F, crownlte) - Exynos 9810

OrangeFox recovery with zip64 support (flashes ROM zips larger than 4 GB).

## Kernel

`prebuilt/Image` and `prebuilt/dtb.img`: DS-ACK V1.15 kernel for the N960F,
permissive (recovery only; the ROM keeps its own kernel).

## Build

Run the "Build OrangeFox crownlte" workflow in GitHub Actions. It syncs OrangeFox 12.1,
builds `recoveryimage`, repacks it into the Samsung 9810 format with
`ofox_repack.py` (DTBH in the dt slot + SEANDROIDENFORCE) and publishes to the
`builds` branch:

- `OrangeFox-crownlte.zip` - flash from any TWRP/OrangeFox; checks the model and the
  image before and after flashing.
- `OrangeFox-crownlte.tar` - Odin (AP).
