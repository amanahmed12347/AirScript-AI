# 03 · Camera architecture

The browser owns the device. Native MediaDevices and MediaStream APIs implement explicit start, permission, startup, active, stop and error transitions. Device and resolution changes replace the original track. Page exit and unmount stop the stream. The default request is 640 × 480. The diagnostics display actual video dimensions and callback FPS where supported.

The camera panel is independent of the processing socket. Starting the camera does not send frames, and enabling processing does not create a saved writing session. [Pipeline and coordinates](../../VISION_PIPELINE.md)
