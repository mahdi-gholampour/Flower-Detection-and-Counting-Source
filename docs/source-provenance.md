# Source provenance

Original archive: flower.zip / Flower recognition.rar. The historical Streamlit application uses Roboflow model `yolov8-flowers-detection/2`, with center-format boxes, counts and OpenCV overlays. The archived source is preserved except for replacing a hardcoded API key with an environment variable and adding the `os` import. The explanatory report, videos and original photos are excluded.

Original application SHA-256: `eb65c79f7969c7b2a0d5ac10bbc47c3a45479690b8c10b9c390967f36172c721`.

A separate checkpoint named `flowers_segmentation_model.pt` (7,450,168 bytes) is present in the archive. SHA-256: `d16369cbb86c5ca77b6a90620b60ba787303f281e728887ae36116392f13491c`. Its ZIP-like serialization was inspected without deserializing pickle contents. The original app does not load it; its architecture, provenance, accuracy and compatibility are unverified. It is not bundled.

The maintained Streamlit interface and `src/flower.py` are portfolio-stage refactors. Synthetic examples are newly generated; they are not detector outputs.
