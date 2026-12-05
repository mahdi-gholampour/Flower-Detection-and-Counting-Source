"""Streamlit interface for the maintained counting pipeline."""
import os
import json
from tempfile import TemporaryDirectory
from pathlib import Path
import streamlit as st
from PIL import Image, UnidentifiedImageError
from src.flower import analyze, annotate

st.set_page_config(page_title='Flower Detection & Counting',layout='wide')
st.title('Flower Detection & Counting')
st.caption('Image-based object counting with a hosted detection model')
mode=st.sidebar.radio('Mode',['Offline fixture','Connected inference'])
threshold=st.sidebar.slider('Minimum confidence',0.0,1.0,0.25,0.05)
if mode=='Offline fixture':
    root=Path(__file__).resolve().parent
    st.info('Generated illustration and supplied fictional predictions; no model is running.')
    with Image.open(root/'examples/synthetic_flowers.png') as source:
        image=source.convert('RGB')
    data=json.loads((root/'examples/predictions.json').read_text(encoding='utf-8'))
    result=analyze(data['predictions'],image.size,threshold)
    st.metric('Retained detections',result['count'])
    left,right=st.columns(2)
    left.image(image,caption='Generated input',use_container_width=True)
    right.image(annotate(image,result),caption='Filtered overlay',use_container_width=True)
    st.json(result['class_counts'])
    st.download_button('Download JSON',json.dumps(result,indent=2),file_name='counts.json',mime='application/json')
    st.stop()
st.info('Only upload images you are authorized to send to the external inference service.')
key=os.getenv('ROBOFLOW_API_KEY')
model_id=os.getenv('ROBOFLOW_MODEL_ID','yolov8-flowers-detection/2')
upload=st.file_uploader('Choose an image',type=['jpg','jpeg','png'])
if upload is not None:
    try:
        with Image.open(upload) as source:
            if source.width*source.height>20_000_000:
                raise ValueError('Image too large')
            image=source.convert('RGB')
    except (ValueError,OSError,UnidentifiedImageError):
        st.error('Please provide a valid image under 20 megapixels.')
        st.stop()
    st.image(image,caption='Original image',use_container_width=True)
    if st.button('Detect and count',disabled=not bool(key)):
        try:
            from inference_sdk import InferenceHTTPClient
            client=InferenceHTTPClient(api_url='https://detect.roboflow.com',api_key=key)
            with TemporaryDirectory() as folder:
                path=Path(folder)/'input.jpg'
                image.save(path,format='JPEG')
                with st.spinner('Processing image...'):
                    response=client.infer(str(path),model_id=model_id)
            result=analyze(response['predictions'],image.size,threshold)
            st.metric('Retained detections',result['count'])
            st.json(result['class_counts'])
            st.image(annotate(image,result),caption='Detection overlay',use_container_width=True)
        except Exception:
            st.error('Inference could not be completed. Check credentials, model and service availability.')
if not key:
    st.caption('Set ROBOFLOW_API_KEY locally to enable connected inference.')
