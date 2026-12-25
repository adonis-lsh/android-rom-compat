#!/system/bin/sh
# Run via adb shell sh < hardware-probe.sh. No input events or audio captured.
for key in ro.product.vendor.device ro.vendor.build.version.sdk ro.vndk.version ro.board.platform; do
    echo "$key=$(getprop "$key")"
done
uname -r
for node in /proc/device-tree/model /proc/device-tree/compatible; do
    [ -r "$node" ] || continue
    echo "$node"
    tr '\000' '\n' < "$node"
done
for node in /dev/dri/* /dev/mali* /dev/dma_heap/* /dev/snd/*; do
    if [ -e "$node" ]; then ls -l "$node"; fi
done
for node in /sys/class/drm/card*-*/status /sys/class/drm/card*-*/modes /sys/class/input/event*/device/name /proc/asound/cards /proc/asound/pcm; do
    [ -r "$node" ] || continue
    echo "$node"
    cat "$node"
done
if [ -r /proc/modules ]; then
    awk '/^(mali|sprd_drm|gsl|novatek|snd_soc_sprd)/ {print $1}' /proc/modules
fi
if command -v tinymix >/dev/null; then tinymix controls; fi
# CPU policy limits in kHz, independent of the marketing model property.
for policy in /sys/devices/system/cpu/cpufreq/policy*; do
    for item in related_cpus cpuinfo_max_freq scaling_available_frequencies; do
        if [ -r "$policy/$item" ]; then
            echo "$policy/$item"
            cat "$policy/$item"
        fi
    done
done
