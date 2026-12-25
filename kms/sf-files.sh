sdk=cache/sf/extract
mkdir -p "$fs/lab"/{lib64/egl,bin/hw}
cp "$sdk"/lib64/hw/android.hardware.graphics.{composer@2.1,mapper@2.0}-impl.so "$fs/lab/lib64/hw/"
cp "$sdk"/lib64/libhwc*adapter.so "$fs/lab/lib64/"
cp "$sdk"/bin/hw/android.hardware.graphics.composer@2.1-service "$fs/lab/bin/hw/"
chmod +x "$fs/lab/bin/hw/"*
cp "$sdk"/manifest.xml "$fs/lab/"
if [ "$SF_GL" = swift ]; then
 python3 kms/verify-swift.py
 cp cache/gfx/egl/lib*swiftshader.so "$fs/lab/lib64/egl/"
 cp cache/gfx/egl/libGLESv1_CM_ss.so "$fs/lab/lib64/"
else
 cp "$sdk"/lib64/egl/*.so "$fs/lab/lib64/egl/"
fi
cp "$sdk"/lib64/{libOpengl*,lib*_enc,libandroidemu}.so "$fs/lab/lib64/"
clang-19 -O2 --target=aarch64-linux-android28 -fuse-ld=lld-19 -nostdlib -fPIE -pie -fno-stack-protector -Wl,--dynamic-linker=/system/bin/linker64 -Lcache/tree/system/lib64 kms/composer-probe.c -lc -ldl -o "$fs/lab/composer-probe"
cp "$sdk"/bin/hw/android.hardware.{graphics.allocator@2.0,configstore@1.1}-service "$fs/lab/bin/hw/"
chmod +x "$fs/lab/bin/hw/"*
cp "$sdk"/lib64/hw/android.hardware.graphics.allocator@2.0-impl.so "$fs/lab/lib64/hw/"
mkdir -p "$fs/lab/etc"
cp -r "$sdk"/etc/seccomp_policy "$fs/lab/etc/"
cp "$sdk"/lib64/libhwminijail.so "$fs/lab/lib64/"
clang-19 -O2 --target=aarch64-linux-android28 -fuse-ld=lld-19 -nostdlib -fPIE -pie -fno-stack-protector -Wl,--dynamic-linker=/system/bin/linker64 -Lcache/tree/system/lib64 kms/egl-probe.c -lc -lEGL -lGLESv2 -o "$fs/lab/egl-probe"
