import numpy as np
import json
import os
from dxa_segmentation.segmentation import *
from dxa_segmentation.unet_segmentation import *

def get_set_of_segmentations(img: np.ndarray, extended_points_list: list | None = None, dividing_line_color: int | list = BLACK_VALUE):

    img_copy = np.copy(img)
    img_cropped, img_divided, img_cropped_divided, verts = None, None, None, None

    if extended_points_list:

        img_divided = np.copy(img_copy)
        verts = []

        for p in range(NUMBER_OF_VERTS):
            extended_points_top = extended_points_list[p]
            extended_points_bottom = extended_points_list[p+1]
            # Trazar la línea inicial entre los dos puntos usando el algoritmo de Bresenham
            
            img_divided = drawDividingLine(extended_points_top, drawDividingLine(extended_points_bottom, img_divided, dividing_line_color), dividing_line_color)
            isolated_vertebra = cropImage(extended_points_top, extended_points_bottom, img_divided)
            verts.append(isolated_vertebra)
        
        img_cropped = cropImage(extended_points_list[0], extended_points_list[NUMBER_OF_GRIDS-1], img_copy)
        img_cropped_divided = cropImage(extended_points_list[0], extended_points_list[NUMBER_OF_GRIDS-1], img_divided)
    
    return {
        ORIGINAL: img_copy,
        CROPPED: img_cropped,
        DIVIDED: img_divided,
        CROPPED_DIVIDED: img_cropped_divided,
        VERTS: verts
    }

def get_heuristic_segmentations(raw_img: np.ndarray, rois_img: np.ndarray):

    column_isolation_result, *_ = getMasks(raw_img, True)
    rois_isolation_result, contours_image, contours = getRoisSegmentation(rois_img, raw_img)
    column_rois_total_pixels, column_rois_proportion =  getColumnMetrics(rois_isolation_result)

    raw_simple_segmented = getSegmentedRaw(raw_img, column_isolation_result, BLACK_VALUE, BLACK_VALUE)

    x1, x2 = discoverXLimits(contours)
    left_grid_points, right_grid_points = getGridPoints(x1, x2, rois_img, contours_image) 
    left_movements = [(0, 1), (-1, 1), (1, 1), (-1, 0), (1, 0)]
    right_movements = [(0, -1), (-1, -1), (1, -1), (-1, 0), (1, 0)]
    exception_especial_left_movement = (0, -1)
    exception_especial_right_movement = (0, 1)
    intersection_left_points, *_ = getIntersectionPoints(left_grid_points, left_movements, exception_especial_left_movement, rois_img, contours_image, raw_img)
    intersection_right_points, *_ = getIntersectionPoints(right_grid_points, right_movements, exception_especial_right_movement, rois_img, contours_image, raw_img)
    extended_points_list = None

    if (len(intersection_left_points) == NUMBER_OF_GRIDS and len(intersection_right_points) == NUMBER_OF_GRIDS):
        extended_points_list = []
        for p in range(NUMBER_OF_GRIDS):
            p1 = intersection_left_points[p]
            p2 = intersection_right_points[p]
            extended_points = getExtendedLinePoints(p1, p2, rois_img.shape[1], rois_img.shape[0])
            extended_points_list.append(extended_points)
        
    # Estas simplemente aplican las divisiones y/o recortes sin modificar al resto de los alrededores de la imagen RAW (obviamente en el caso del recorte se afecta hacia arriba de la primera grilla y hacia abajo de la segunda pero sin modificar el resto). Estas son las que se usan como entradas a los modelos posteriormente
    raw_simple_set = get_set_of_segmentations(raw_img, extended_points_list)
    raw_img_heatmap = cv2.applyColorMap(raw_img, cv2.COLORMAP_JET)
    raw_simple_set_heatmap = get_set_of_segmentations(raw_img_heatmap, extended_points_list, dividing_line_color=WHITE_VALUE)
    
    # La gran diferencia de estas respecto a las anteriores es que la columna se encuentra como RAW pero el resto de la imagen en negro
    raw_simple_segmented_set = get_set_of_segmentations(raw_simple_segmented, extended_points_list)
    raw_simple_segmented_heatmap = cv2.applyColorMap(raw_simple_segmented, cv2.COLORMAP_JET)
    raw_simple_segmented_set_heatmap = get_set_of_segmentations(raw_simple_segmented_heatmap, extended_points_list, dividing_line_color=WHITE_VALUE)
    #column_isolation_result, *_ = getMasks(raw_simple_set[CROPPED], True)
    #column_isolation_result, contours_image, contours, column_total_pixels, column_proportion = getMasks(raw_img, True, extended_points_list[-1], extended_points_list[0])
    mask_simple_segmented_set = get_set_of_segmentations(column_isolation_result, extended_points_list)
    
    if (IDEAL_ROIS_UPPER_PROPORTION > column_rois_proportion > IDEAL_ROIS_LOWER_PROPORTION):
        raw_segmented_by_rois = getSegmentedRaw(raw_img, rois_isolation_result, BLACK_VALUE, BLACK_VALUE)
        raw_segmented_by_rois_set = get_set_of_segmentations(raw_segmented_by_rois, extended_points_list)
        raw_segmented_by_rois_heatmap = cv2.applyColorMap(raw_segmented_by_rois, cv2.COLORMAP_JET)
        raw_segmented_by_rois_set_heatmap = get_set_of_segmentations(raw_segmented_by_rois_heatmap, extended_points_list, dividing_line_color=WHITE_VALUE)
        mask_rois_set = get_set_of_segmentations(rois_isolation_result, extended_points_list)
    else:
        raw_segmented_by_rois_set = None
        raw_segmented_by_rois_set_heatmap = None
        mask_rois_set = None

    return raw_simple_set, raw_simple_set_heatmap, raw_simple_segmented_set, raw_simple_segmented_set_heatmap, mask_simple_segmented_set, raw_segmented_by_rois_set, raw_segmented_by_rois_set_heatmap, mask_rois_set, extended_points_list

def get_model_file_path(model_name, load_general_model):

    models_path = get_models_resource_path()
    directory_path = os.path.join(models_path, model_name)
    for file in os.listdir(directory_path):
        if file.endswith('.pth'):
            if (load_general_model and FOLD not in file) or (not load_general_model and FOLD in file):
                return os.path.join(directory_path, file)
    return None

def get_model_configuration(model_name):

    models_path = get_models_resource_path()
    path = os.path.join(models_path, model_name, "config.json")
    try:
        if not os.path.exists(path):
            raise FileNotFoundError(f"The model's config file could not be read: {path}")
        with open(path, 'r', encoding='utf-8') as f:
            config = json.load(f)
            return config
    except Exception as e:
        print("Error loading model configuration: ", e)
    return None

def get_segmentations(raw_img: np.ndarray, rois_img: np.ndarray, model_name: str = None):

    raw_simple_set, raw_simple_set_heatmap, raw_simple_segmented_set, raw_simple_segmented_set_heatmap, mask_simple_segmented_set, raw_segmented_by_rois_set, raw_segmented_by_rois_set_heatmap, mask_rois_set, extended_points_list = get_heuristic_segmentations(raw_img, rois_img)
    raw_model_set, raw_model_set_heatmap, mask_model_set = None, None, None
    
    if model_name is not None:
        model_configuration = get_model_configuration(model_name)
        if model_configuration is not None:
            loss = model_configuration.get(LOSS, None)
            input_division = model_configuration.get(INPUT_DIVISION, None)
            input_shape = model_configuration.get(INPUT_SHAPE, None)
            initial_filters = model_configuration.get(INITIAL_FILTERS, None)
            model_type = model_configuration.get(MODEL_TYPE, None)
            masks_pos_processing = model_configuration.get(MASKS_POS_PROCESSING, NO)
            upsampling_type = model_configuration.get(UPSAMPLING_TYPE, None)
            if loss in (CROSS_ENTROPY, BCE_LOGITS, BCE, DICE_FOCAL, DICE_FOCAL_LOGITS) and input_division in (
                            CROPPED, CROPPED_DIVIDED) and input_shape in (MODEL_IMAGES_SIZE, MODEL_ALTERNATIVE_IMAGES_SIZE) and initial_filters in (
                            SMALL_MODEL_INITIAL_FILTERS, LARGE_MODEL_INITIAL_FILTERS) and model_type in (
                            GENERAL, FOLD) and masks_pos_processing in (YES, NO) and upsampling_type in (TRANSPOSE_UPSAMPLING, BICUBIC_UPSAMPLING):
                model_image_base = raw_simple_set[input_division]
                if model_image_base is not None:
                    model_file_path = get_model_file_path(model_name, model_type == GENERAL)
                    if model_file_path is not None:
                        device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
                        print(f"Using device {device} for model inference")
                        print("{} masks pos-processing on model segmentation".format("Applying" if masks_pos_processing == YES else "Not applying"))

                        model_image = getAdaptedImage(model_image_base, False, new_heigh=input_shape, new_width=input_shape)
                        tensor_model_image = torch.tensor(model_image / 255.0).permute(2, 0, 1).float()  # [C, H, W]

                        # Agregar dimensión del batch
                        batch_tensor_model_image = tensor_model_image.unsqueeze(0)  # [1, C, H, W]

                        if loss == CROSS_ENTROPY:
                            model = UNET(3, initial_filters, 2, upsampling_type) # ya que con cross entropy se espera una salida de 2 canales
                        else:
                            model = UNET(3, initial_filters, 1, upsampling_type) # ya que con binary cross entropy y binary cross entropy with logits se espera una salida de 1 canal
                        if torch.cuda.is_available():
                            model.load_state_dict(torch.load(model_file_path))
                        else:
                            model.load_state_dict(torch.load(model_file_path, map_location=torch.device('cpu')))
                        batch_tensor_model_image = batch_tensor_model_image.to(device, dtype=torch.float32)
                        # Enviar al modelo
                        model.eval()
                        model = model.to(device)
                        
                        with torch.no_grad():
                            scores = model(batch_tensor_model_image)
                            mask = get_prediction_mask(scores, masks_pos_processing == YES, loss)
                        
                        model_mask_resized = getAdaptedImage(mask, True, new_heigh=model_image_base.shape[0], new_width=model_image_base.shape[1])
                        binary_mask = (model_mask_resized == 255).astype(np.uint8)

                        if len(model_image_base.shape) == 3 and model_image_base.shape[2] == 3:
                            binary_mask = cv2.merge([binary_mask]*3)

                        raw_model = cv2.bitwise_and(model_image_base, model_image_base, mask=binary_mask if model_image_base.ndim == 2 else None) if model_image_base.ndim == 2 else model_image_base * binary_mask
                        raw_model_set = get_set_of_segmentations(raw_model, extended_points_list)
                        raw_model_heatmap = cv2.applyColorMap(raw_model, cv2.COLORMAP_JET)
                        raw_model_set_heatmap = get_set_of_segmentations(raw_model_heatmap, extended_points_list, dividing_line_color=WHITE_VALUE)
                        mask_model_set = get_set_of_segmentations(model_mask_resized, extended_points_list)
                    else:
                        print(f"Error loading model file: The model file for '{model_name}' could not be found")
                else:
                    print("Error segmenting image: The model base for the segmentation could not be obtained")
            else:
                print(f"Error loading model configuration: The only supported losses are '{CROSS_ENTROPY}', '{BCE_LOGITS}', '{BCE}', '{DICE_FOCAL}' and '{DICE_FOCAL_LOGITS}' / The only supported input divisions are '{CROPPED}' and '{CROPPED_DIVIDED}' / The only supported input sizes are '{MODEL_IMAGES_SIZE}' and '{MODEL_ALTERNATIVE_IMAGES_SIZE}' / The only supported initial filters are '{SMALL_MODEL_INITIAL_FILTERS}' and '{LARGE_MODEL_INITIAL_FILTERS}' / The only supported model shapes are '{GENERAL}' and '{FOLD}' / The only supported mask pos processing options are '{YES}' and '{NO}' / The only supported upsampling types are '{TRANSPOSE_UPSAMPLING}' and '{BICUBIC_UPSAMPLING}'. The provided configuration does not match these requirements.")

    return { # las completas en realidad son las CROPPED aca porque se busca aislar las vertebras L1, L2, L3 y L4
        # no hay mascaras originales ya que serian las ground truth (excepto que mas adelante se permita cargar una ground truth)
        "ORIGINAL_NORMAL_COMPLETE": raw_simple_set[CROPPED],
        "ORIGINAL_NORMAL_COMPLETE_GRIDS": raw_simple_set[CROPPED_DIVIDED],
        "ORIGINAL_NORMAL_VERTS": raw_simple_set[VERTS],
        "ORIGINAL_HEATMAP_COMPLETE": raw_simple_set_heatmap[CROPPED],
        "ORIGINAL_HEATMAP_COMPLETE_GRIDS": raw_simple_set_heatmap[CROPPED_DIVIDED],
        "ORIGINAL_HEATMAP_VERTS": raw_simple_set_heatmap[VERTS],

        "CLASSIC_NORMAL_COMPLETE": raw_simple_segmented_set[CROPPED],
        "CLASSIC_NORMAL_COMPLETE_GRIDS": raw_simple_segmented_set[CROPPED_DIVIDED],
        "CLASSIC_NORMAL_VERTS": raw_simple_segmented_set[VERTS],
        "CLASSIC_HEATMAP_COMPLETE": raw_simple_segmented_set_heatmap[CROPPED],
        "CLASSIC_HEATMAP_COMPLETE_GRIDS": raw_simple_segmented_set_heatmap[CROPPED_DIVIDED],
        "CLASSIC_HEATMAP_VERTS": raw_simple_segmented_set_heatmap[VERTS],
        "CLASSIC_BINARY_COMPLETE": mask_simple_segmented_set[CROPPED],
        "CLASSIC_BINARY_COMPLETE_GRIDS": mask_simple_segmented_set[CROPPED_DIVIDED],
        "CLASSIC_BINARY_VERTS": mask_simple_segmented_set[VERTS],

        "ROIS_NORMAL_COMPLETE": raw_segmented_by_rois_set[CROPPED],
        "ROIS_NORMAL_COMPLETE_GRIDS": raw_segmented_by_rois_set[CROPPED_DIVIDED],
        "ROIS_NORMAL_VERTS": raw_segmented_by_rois_set[VERTS],
        "ROIS_HEATMAP_COMPLETE": raw_segmented_by_rois_set_heatmap[CROPPED],
        "ROIS_HEATMAP_COMPLETE_GRIDS": raw_segmented_by_rois_set_heatmap[CROPPED_DIVIDED],
        "ROIS_HEATMAP_VERTS": raw_segmented_by_rois_set_heatmap[VERTS],
        "ROIS_BINARY_COMPLETE": mask_rois_set[CROPPED],
        "ROIS_BINARY_COMPLETE_GRIDS": mask_rois_set[CROPPED_DIVIDED],
        "ROIS_BINARY_VERTS": mask_rois_set[VERTS],

        # si el input division es cropped divided quiere decir que los inputs del modelo ya reciben la division de grillas, por lo que no se puede obtener la version completa sin grillas del output
        "MODEL_NORMAL_COMPLETE": raw_model_set[CROPPED] if raw_model_set is not None and input_division != CROPPED_DIVIDED else None,
        "MODEL_NORMAL_COMPLETE_GRIDS": raw_model_set[CROPPED_DIVIDED] if raw_model_set is not None else None,
        "MODEL_NORMAL_VERTS": raw_model_set[VERTS] if raw_model_set is not None else None,
        "MODEL_HEATMAP_COMPLETE": raw_model_set_heatmap[CROPPED] if raw_model_set_heatmap is not None and input_division != CROPPED_DIVIDED else None,
        "MODEL_HEATMAP_COMPLETE_GRIDS": raw_model_set_heatmap[CROPPED_DIVIDED] if raw_model_set_heatmap is not None else None,
        "MODEL_HEATMAP_VERTS": raw_model_set_heatmap[VERTS] if raw_model_set_heatmap is not None else None,
        "MODEL_BINARY_COMPLETE": mask_model_set[CROPPED] if mask_model_set is not None and input_division != CROPPED_DIVIDED else None,
        "MODEL_BINARY_COMPLETE_GRIDS": mask_model_set[CROPPED_DIVIDED] if mask_model_set is not None else None,
        "MODEL_BINARY_VERTS": mask_model_set[VERTS] if mask_model_set is not None else None
    }

