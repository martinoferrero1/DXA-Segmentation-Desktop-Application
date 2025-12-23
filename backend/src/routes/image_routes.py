from flask import Blueprint, request, jsonify
from controllers.segmentation_controller import segment_image_controller, convert_tif_to_png_controller, get_tif_to_download_controller, get_models_controller, get_model_config_controller

image_bp = Blueprint('image_routes', __name__)

@image_bp.route('/segment', methods=['POST']) # la semantica es POST y no GET principalmente porque requiere un procesamiento complejo, recibe archivos (no son parametros por query params) y ademas el resultado se construye, no estaba almacenado previamente
def segment_image_route():
    model_name = request.form.get('model_name', None)
    raw_image = request.files.get('raw')
    rois_image = request.files.get('rois')

    if not raw_image:
        return jsonify({'error': 'No spine DXA image provided'}), 400
    if not rois_image:
        return jsonify({'error': 'No ROIs image provided'}), 400

    return segment_image_controller(raw_image, rois_image, model_name)

@image_bp.route('/convert', methods=['POST']) # la semantica es POST y no GET principalmente porque requiere un procesamiento complejo, recibe archivos (no son parametros por query params) y ademas el resultado se construye, no estaba almacenado previamente
def convert_tif_to_png_route():
    image = request.files.get('image')

    if not image:
        return jsonify({'error': 'No spine DXA image provided'}), 400
    
    return convert_tif_to_png_controller(image)

@image_bp.route('/get-tiff-to-download', methods=['POST'])
def get_tiff_to_downlaod_route():
    data = request.get_json()
    base64_str = data.get('base64')

    if not base64_str:
        return jsonify({'error': 'No base64 string provided'}), 400

    return get_tif_to_download_controller(base64_str)

@image_bp.route('/get-models', methods=['GET'])
def get_models_route():
    return get_models_controller()

@image_bp.route('/get-model-config/<model_name>', methods=['GET'])
def get_model_config_route(model_name):
    return get_model_config_controller(model_name)

@image_bp.route('/health', methods=['GET']) # para chequear que ya se levanto el servidor local
def health():
    return "OK", 200