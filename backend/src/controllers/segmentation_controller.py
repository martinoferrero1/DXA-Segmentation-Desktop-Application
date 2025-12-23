from flask import jsonify, send_file, request
from werkzeug.utils import secure_filename
from dxa_segmentation.main import get_segmentations
from dxa_segmentation.unet_segmentation import get_models_resource_path
from io import BytesIO
import cv2
import base64
import numpy as np
import logging
import os

def to_base64(img, is_rgb=False):
    if is_rgb:
        img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
    success, buffer = cv2.imencode(".png", img)
    if not success:
        raise Exception("Encoding error")
    b64 = base64.b64encode(buffer).decode("utf-8")
    return f"data:image/png;base64,{b64}"

def segment_image_controller(raw_file, rois_file, model_name=None):
    try:
        # Leer imagen RAW (grayscale)
        raw_arr = np.frombuffer(raw_file.read(), np.uint8)
        raw_img = cv2.imdecode(raw_arr, cv2.IMREAD_GRAYSCALE)
        if raw_img is None:
            return jsonify({"error": "Invalid RAW image"}), 400

        # Leer imagen ROIs (RGB)
        rois_arr = np.frombuffer(rois_file.read(), np.uint8)
        rois_bgr = cv2.imdecode(rois_arr, cv2.IMREAD_COLOR)
        if rois_bgr is None:
            return jsonify({"error": "Invalid ROIs image"}), 400
        
        segmentations = get_segmentations(raw_img, rois_bgr, model_name=model_name)
        for seg_key in segmentations:
            seg = segmentations[seg_key]
            if seg is not None:
                if isinstance(seg, list):
                    for i in range(len(seg)):
                        seg[i] = to_base64(seg[i])
                else:
                    segmentations[seg_key] = to_base64(seg)
        
        return jsonify(segmentations), 200

    except Exception as e:
        print("Error segmenting image", e)
        return jsonify({"error": "Failed to segment the image"}), 500

def convert_tif_to_png_controller(file):
    try:
        if not file or file.filename == '':
            return jsonify({'error': 'No image provided to convert to PNG'}), 400
        
        filename = secure_filename(file.filename)
        logging.info(f"Converting image: {filename}")

        nparr = np.frombuffer(file.read(), np.uint8)

        image = cv2.imdecode(nparr, cv2.IMREAD_UNCHANGED) 
        if image is None:
            return jsonify({'error': 'Invalid image data'}), 400

        success, encoded_image = cv2.imencode('.png', image)
        if not success:
            raise Exception("Error converting image to PNG")

        img_bytes = BytesIO(encoded_image.tobytes())
        img_bytes.seek(0)

        return send_file(
            img_bytes,
            mimetype='image/png',
            as_attachment=False,
            download_name=None
        ), 200

    except Exception as e:
        print(f"Error converting image to PNG: {e}")
        return jsonify({'error': 'Failed to convert the image to PNG'}), 500
    
def get_tif_to_download_controller(base64_str):
    try:
        if not base64_str:
            return jsonify({"error": "Invalid base_64 image"}), 400

        image_data = base64.b64decode(base64_str.split(',')[-1])
        np_arr = np.frombuffer(image_data, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_UNCHANGED)
        if img is None:
            return jsonify({"error": "The image could not be decoded "}), 400

        success, encoded_image = cv2.imencode('.tiff', img)
        if not success:
            raise Exception("Error getting TIFF image to download")

        img_bytes = BytesIO(encoded_image.tobytes())
        img_bytes.seek(0)

        return send_file(
            img_bytes,
            mimetype='image/tiff',
            as_attachment=False,
            download_name=None
        ), 200

    except Exception as e:
        print(f"Error getting TIFF image to download: {e}")
        return jsonify({'error': 'Failed to get TIFF image to download'}), 500
    
def get_models_controller():
    try:
        models_path = get_models_resource_path()
        if not os.path.exists(models_path):
            return jsonify({"error": "Models directory does not exist"}), 404
        
        models = [d for d in os.listdir(models_path) if os.path.isdir(os.path.join(models_path, d)) and not d.startswith('.')]
        if not models:
            return jsonify({"error": "No models found"}), 404
        
        return jsonify({"models": models}), 200

    except Exception as e:
        print(f"Error getting models: {e}")
        return jsonify({'error': 'Failed to get models'}), 500

def get_model_config_controller(model_name):
    try:
        if not model_name:
            return jsonify({"error": "Model name is required"}), 400
        
        models_path = get_models_resource_path()
        model_path = os.path.join(models_path, model_name)
        if not os.path.exists(model_path):
            return jsonify({"error": f"Model '{model_name}' does not exist"}), 404
        
        config_file = os.path.join(model_path, 'config.json')
        if not os.path.exists(config_file):
            return jsonify({"error": f"Config file for model '{model_name}' does not exist"}), 404
        with open(config_file, 'r') as f:
            config = f.read()
        return config, 200

    except Exception as e:
        print(f"Error getting model config: {e}")
        return jsonify({'error': 'Failed to get model config'}), 500

        
        

