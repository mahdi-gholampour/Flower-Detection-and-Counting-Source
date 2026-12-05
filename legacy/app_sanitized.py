import os
import streamlit as st
from PIL import Image
import numpy as np
import requests
import base64
from io import BytesIO
from inference_sdk import InferenceHTTPClient
import cv2

CLIENT = InferenceHTTPClient(
    api_url="https://detect.roboflow.com",
    api_key=os.environ["ROBOFLOW_API_KEY"]
)

MODEL_ID = "yolov8-flowers-detection/2"

st.title("شمارش گل‌ها")
st.write("یک تصویر از طبیعت یا بوته گل آپلود کن تا تعداد گل‌ها شمرده شود.")

uploaded_file = st.file_uploader("تصویر خود را انتخاب کنید", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    image = Image.open(uploaded_file).convert("RGB")
    st.image(image, caption="تصویر ورودی", use_container_width=True)

    if st.button("شمارش گل‌ها"):
        with st.spinner("در حال ارسال تصویر به Roboflow..."):

            buffered = BytesIO()
            image.save(buffered, format="JPEG")
            img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")

            response = CLIENT.infer(img_str, model_id=MODEL_ID)

            detections = response.get("predictions", [])
            count = len(detections)

            st.success(f"تعداد گل‌های شناسایی‌شده: {count} عدد")

            img_np = np.array(image)
            for det in detections:
                x, y, w, h = det["x"], det["y"], det["width"], det["height"]
                x1, y1 = int(x - w/2), int(y - h/2)
                x2, y2 = int(x + w/2), int(y + h/2)
                color = (255, 0, 0)
                img_np = cv2.rectangle(img_np, (x1, y1), (x2, y2), color, 2)
                img_np = cv2.putText(img_np, det["class"], (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

            st.image(img_np, caption="تصویر همراه با گل‌های شناسایی‌شده", use_container_width=True)
