"""Report observed milestones separately, including known startup failures."""
import re
from pathlib import Path
import sys
data=Path(sys.argv[1]).read_text()
for label,rx in [
 ('property','hwservicemanager.ready=true add=0'),
 ('factory','Pie HIDL_FETCH_IComposer default returned interface'),
 ('composer',r'^Y android.hardware.graphics.composer@2.1::IComposer/default'),
 ('allocator',r'^Y android.hardware.graphics.allocator@2.0::IAllocator/default'),
 ('configstore',r'^Y android.hardware.configstore@1.0::ISurfaceFlingerConfigs/default'),
 ('pbuffer_pixels','EGL_PASS 512 RGBA pixel checks'),
 ('sf_swiftshader',r'SurfaceFlinger: renderer +: Google SwiftShader'),
 ('sf_allocation_failure',r'GraphicBufferAllocator: Failed to allocate'),
 ('sf_init',"main thread ready to run"),
 ('egl_pipe_error','failed to connect to opengles pipe'),
 ('egl_init_error',r'eglInitialize.* failed'),
 ('sf_crash',r'Fatal signal .*\(surfaceflinger\)'),
 ('sf_registered',r'^Service SurfaceFlinger: found')]:
 print(label,bool(re.search(rx,data,re.M)))
