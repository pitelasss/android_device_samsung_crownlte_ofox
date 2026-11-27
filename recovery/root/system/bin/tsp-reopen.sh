#!/system/bin/sh
# Touchscreen fix for replacement panels.
# The recovery opens the input devices right at boot. If that happens before the
# sec_ts driver has finished reading the touch IC (info_work), sec_ts_input_open()
# returns early and the IC stays in low-power mode: no touch events at all (only
# the S Pen works). Closing and reopening the input device once the driver is
# ready switches the IC to normal touch mode. Harmless on original panels.
sleep 6
for n in /sys/class/input/input*/name; do
  [ "$(cat $n 2>/dev/null)" = "sec_touchscreen" ] || continue
  d=${n%/name}
  echo 0 > $d/enabled
  sleep 1
  echo 1 > $d/enabled
done
