# 04 · OpenCV pipeline

Pillow inspects JPEG signatures, format and dimensions before native imdecode. NumPy views the byte buffer, OpenCV decodes BGR with EXIF rotation disabled, then performs original, grayscale, Gaussian blur, fixed binary threshold, Canny or adaptive threshold and encodes a bounded JPEG. Dimensions remain stable through the transformation. Transformations are diagnostics for future capture work. [Implementation](../../backend/ml/vision/pipeline.py)
