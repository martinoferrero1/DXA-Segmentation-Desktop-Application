import numpy as np
import cv2

from dxa_segmentation.image_analysis import discoverXLimits, getGridPoints, getIntersectionPoints, getIrrelevantAreasMask, getColumnMetrics, getRoisBlackLinePoints
from dxa_segmentation.image_manipulation import getExtendedLinePoints, drawDividingLine, cropImage, cropImageSpecial
from dxa_segmentation.column_mask import ffMorph, floodfill
from dxa_segmentation.consts import (WHITE_VALUE, BLACK_VALUE, IDEAL_COLUMN_UPPER_PROPORTION, IDEAL_COLUMN_LOWER_PROPORTION, 
            INVALID_COLUMN_PROPORTION, IRRELEVANT_AREAS_LOWER_LIMIT_PROPORTION, IDEAL_ROIS_LOWER_PROPORTION,
            IDEAL_ROIS_UPPER_PROPORTION, NUMBER_OF_VERTS, NUMBER_OF_GRIDS, MODEL_IMAGES_SIZE, MODEL_ALTERNATIVE_IMAGES_SIZE,
            ORIGINAL, CROPPED, DIVIDED, CROPPED_DIVIDED, VERTS, LOSS, INPUT_DIVISION, INPUT_SHAPE, INITIAL_FILTERS, SMALL_MODEL_INITIAL_FILTERS,
            LARGE_MODEL_INITIAL_FILTERS, MODEL_TYPE, MASKS_POS_PROCESSING, YES, NO, CROSS_ENTROPY, BCE, BCE_LOGITS, DICE_FOCAL, DICE_FOCAL_LOGITS,
            GENERAL, FOLD, UPSAMPLING_TYPE, TRANSPOSE_UPSAMPLING, BICUBIC_UPSAMPLING, MODELS_PATH)


def expandToSize(img: np.ndarray, is_mask: bool, new_heigh: int, new_width : int, extra_top_left: bool):

    if is_mask:
        black = BLACK_VALUE
    else:
        black = [BLACK_VALUE, BLACK_VALUE, BLACK_VALUE]

    h, w = img.shape[:2]

    top = abs(new_heigh - h) // 2
    bottom = abs(new_heigh - h) - top
    left = abs(new_width - w) // 2
    right = abs(new_width - w) - left

    if extra_top_left: # Para los casos donde ya se habia hecho una expansion o reduccion donde la cantidad de verticales u horizontales a agregar no era par, por lo que si se hace nuevamente el mismo tipo de operacion (sea expansion o reduccion dependiendo el caso), se debe agregar la columna o fila sobrante en el otro eje
        if (new_heigh - h) % 2 != 0:
            top += 1
            bottom -= 1
        if (new_width - w) % 2 != 0:
            left += 1
            right -= 1

    if (new_heigh > h):
        resized_img = cv2.copyMakeBorder(img, top, bottom, 0, 0, cv2.BORDER_CONSTANT, value = black)
    else:
        resized_img = img[top: h - bottom, 0:w]

    if (new_width > w):
        resized_img = cv2.copyMakeBorder(resized_img, 0, 0, left, right, cv2.BORDER_CONSTANT, value = black)
    else:
        resized_img = resized_img[0:new_heigh, left: w - right]
    
    return resized_img

def getAdaptedImage(img: np.ndarray, is_mask: bool, new_heigh: int = MODEL_IMAGES_SIZE, new_width : int = MODEL_IMAGES_SIZE, extra_top_left: bool = False):
    
    if is_mask:
        if (len(img.shape) == 2):
            img_copy = np.copy(img)
            return expandToSize(img_copy, True, new_heigh, new_width, extra_top_left)
        return expandToSize(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), True, new_heigh, new_width, extra_top_left)
    else:
        if (len(img.shape) == 3):
            return expandToSize(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), False, new_heigh, new_width, extra_top_left)
        return expandToSize(cv2.cvtColor(img, cv2.COLOR_GRAY2RGB), False, new_heigh, new_width, extra_top_left)

def getSegmentedColumn(floodfill_img: np.ndarray, lowest_areas_proportion: float):

    irrelevant_areas_mask = getIrrelevantAreasMask(floodfill_img, lowest_areas_proportion)
    black_image = np.zeros_like(floodfill_img)
    column_isolation_result = np.where(irrelevant_areas_mask == WHITE_VALUE, black_image, floodfill_img)
    contours, _ = cv2.findContours(column_isolation_result, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contours_image = np.zeros_like(column_isolation_result)
    cv2.drawContours(contours_image, contours, -1, (WHITE_VALUE, WHITE_VALUE, WHITE_VALUE), 1)

    return column_isolation_result, contours_image, contours

def getSegmentedRaw(raw_img: np.ndarray, mask: np.ndarray, color_on_mask: int, color_on_segmentation):

    raw_img_copy = np.copy(raw_img)
    if (len( raw_img_copy.shape) == 3):
        raw_img_copy[mask == color_on_mask] = [color_on_segmentation, color_on_segmentation, color_on_segmentation]
    else:
        raw_img_copy[mask == color_on_mask] = color_on_segmentation

    return raw_img_copy

def columnSegmentation(raw_gray: np.ndarray, pair_floodfill: tuple[tuple], lowest_areas_proportion: float):

    _, floodfill_img, threshold = ffMorph(raw_gray, pair_floodfill[0], pair_floodfill[1])
    column_isolation_result, contours_image, contours = getSegmentedColumn(floodfill_img, lowest_areas_proportion)
    return column_isolation_result, contours_image, contours, threshold

def getFloodFillInitialPoints(raw_img: np.ndarray):

    heigh, width = raw_img.shape[:2]
    y_limit = heigh - 1
    x_limit = width - 1
    y_1_2 = int (heigh / 2)
    y_3_8 = int (heigh * 3 / 8)
    y_5_8 = int (heigh * 5 / 8)

    left_initial_points = ((0, y_1_2), (0, 0), (0, y_3_8), (0, y_5_8), (0, y_limit))
    right_initial_points = ((x_limit, y_1_2), (x_limit, 0), (x_limit, y_3_8), (x_limit, y_5_8), (x_limit, y_limit))


    combination_points = []

    for point_left in left_initial_points:
        for point_right in right_initial_points:
            combination_points.append((point_left, point_right))
    
    return combination_points

def adjustMaskByProportion(
    image,
    mask_init,
    countours_image_init,
    countours_init,
    min_prop,
    max_prop,
    floodfill_initial_points,
    max_iter=100,
    dilate_kernel_size=5,
):
    total_pix = image.size
    min_area = int(min_prop * total_pix)
    max_area = int(max_prop * total_pix)

    initial_area, initial_proportion_area = getColumnMetrics(mask_init)

    if min_area <= initial_area <= max_area:
        return mask_init, countours_image_init, countours_init, initial_area, initial_proportion_area

    kernel = np.ones((dilate_kernel_size, dilate_kernel_size), np.uint8)
    
    if initial_area < min_area:
        region_mask = cv2.dilate(mask_init.astype(np.uint8), kernel, iterations=1)
        region_mask, countours_image_init, countours_init = getSegmentedColumn(region_mask, IRRELEVANT_AREAS_LOWER_LIMIT_PROPORTION)
    else:
        region_mask = mask_init

    region_vals = image[mask_init > 0]
    lo = int(np.min(region_vals))
    hi = int(np.max(region_vals))
    
    best_thresh = lo
    best_area, best_proportion_area = initial_area, initial_proportion_area
    best_contours_image, best_contours = countours_image_init, countours_init
    best_mask = mask_init

    for _ in range(max_iter):
        mid = (lo + hi) // 2
        mask_temp = ((image >= mid) & (region_mask > 0)).astype(np.uint8) * 255
        best_floodfill_transform, best_floodfill_transform_proportion = None, None
        for pair in floodfill_initial_points:
            floodfill_img = floodfill(mask_temp, pair[0], pair[1])
            _, column_floodfill_proportion_partial = getColumnMetrics(floodfill_img)
            if (best_floodfill_transform == None or column_floodfill_proportion_partial < best_floodfill_transform_proportion):
                best_floodfill_transform = floodfill_img
                if (column_floodfill_proportion_partial < INVALID_COLUMN_PROPORTION):
                    break
        mask_temp, contours_image_partial, contours_partial = getSegmentedColumn(best_floodfill_transform, 0.05)
        area, proportion_area = getColumnMetrics(mask_temp)
        
        if min_area <= area <= max_area:
            best_thresh = mid
            best_area = area
            best_proportion_area = proportion_area
            best_contours_image = contours_image_partial
            best_contours = contours_partial
            best_mask = mask_temp
            break
        elif area > max_area:
            lo = mid + 1
        else:
            hi = mid - 1
            region_mask = cv2.dilate(region_mask.astype(np.uint8), kernel, iterations=1)

        if abs(area - (min_area + max_area) / 2) < abs(best_area - (min_area + max_area) / 2):
            best_thresh = mid
            best_area = area
            best_proportion_area = proportion_area
            best_contours_image = contours_image_partial
            best_contours = contours_partial
            best_mask = mask_temp              

    return best_mask, best_contours_image, best_contours, best_area, best_proportion_area

def adjustMaskByProportionSpecial(
    image,
    mask_init,
    countours_image_init,
    countours_init,
    min_prop,
    max_prop,
    floodfill_initial_points,
    max_iter=100,
    dilate_kernel_size=5,
    bottom_line_points=None,
    top_line_points=None
):
    total_pix = image.size
    min_area = int(min_prop * total_pix)
    max_area = int(max_prop * total_pix)

    mask_rest_init = cropImageSpecial(top_line_points, bottom_line_points, mask_init)

    initial_area, initial_proportion_area = getColumnMetrics(mask_rest_init)

    if min_area <= initial_area <= max_area:
        return mask_init, countours_image_init, countours_init, initial_area, initial_proportion_area

    kernel = np.ones((dilate_kernel_size, dilate_kernel_size), np.uint8)
    
    if initial_area < min_area:
        region_mask = cv2.dilate(mask_init.astype(np.uint8), kernel, iterations=1)
        region_mask, countours_image_init, countours_init = getSegmentedColumn(region_mask, IRRELEVANT_AREAS_LOWER_LIMIT_PROPORTION)
    else:
        region_mask = mask_init

    region_vals = image[mask_init > 0]
    lo = int(np.min(region_vals))
    hi = int(np.max(region_vals))
    
    best_thresh = lo
    best_area, best_proportion_area = initial_area, initial_proportion_area
    best_contours_image, best_contours = countours_image_init, countours_init
    best_mask = mask_init

    for _ in range(max_iter):
        mid = (lo + hi) // 2
        mask_temp = ((image >= mid) & (region_mask > 0)).astype(np.uint8) * 255
        best_floodfill_transform, best_floodfill_transform_proportion = None, None
        for pair in floodfill_initial_points:
            floodfill_img = floodfill(mask_temp, pair[0], pair[1])
            _, column_floodfill_proportion_partial = getColumnMetrics(floodfill_img)
            if (best_floodfill_transform == None or column_floodfill_proportion_partial < best_floodfill_transform_proportion):
                best_floodfill_transform = floodfill_img
                if (column_floodfill_proportion_partial < INVALID_COLUMN_PROPORTION):
                    break
        mask_temp, contours_image_partial, contours_partial = getSegmentedColumn(best_floodfill_transform, 0.05)
        mask_rest_temp = cropImageSpecial(top_line_points, bottom_line_points, mask_temp)
        area, proportion_area = getColumnMetrics(mask_rest_temp)
        
        if min_area <= area <= max_area:
            best_thresh = mid
            best_area = area
            best_proportion_area = proportion_area
            best_contours_image = contours_image_partial
            best_contours = contours_partial
            best_mask = mask_temp
            break
        elif area > max_area:
            lo = mid + 1
        else:
            hi = mid - 1
            region_mask = cv2.dilate(region_mask.astype(np.uint8), kernel, iterations=1)

        if abs(area - (min_area + max_area) / 2) < abs(best_area - (min_area + max_area) / 2):
            best_thresh = mid
            best_area = area
            best_proportion_area = proportion_area
            best_contours_image = contours_image_partial
            best_contours = contours_partial
            best_mask = mask_temp              

    return best_mask, best_contours_image, best_contours, best_area, best_proportion_area


def getMasks(raw_img: np.ndarray, histogram_displacement: bool, bottom_line_points=None, top_line_points=None):

    if len(raw_img.shape) == 3:  # Verifica si tiene 3 canales (BGR)
        raw_gray = cv2.cvtColor(raw_img, cv2.COLOR_BGR2GRAY)  # Convertir a escala de grises
    else:
        raw_gray = np.copy(raw_img)

    floodfill_initial_points = getFloodFillInitialPoints(raw_gray)

    column_isolation_result, contours_image, contours, threshold = None, None, None, None
    column_total_pixels, column_proportion = None, None
    best_floodfill_pair = None

    for pair in floodfill_initial_points:
        column_isolation_partial, contours_image_partial, contours_partial, threshold_partial = columnSegmentation(raw_gray, pair, IRRELEVANT_AREAS_LOWER_LIMIT_PROPORTION) 
        column_total_pixels_partial, column_proportion_partial = getColumnMetrics(column_isolation_partial)
        if (column_proportion == None or column_proportion_partial < column_proportion):
            column_isolation_result = column_isolation_partial
            contours_image = contours_image_partial
            contours = contours_partial
            threshold = threshold_partial
            column_total_pixels = column_total_pixels_partial
            column_proportion = column_proportion_partial
            best_floodfill_pair = pair
            if (column_proportion < INVALID_COLUMN_PROPORTION):
                break
    
    if histogram_displacement:
        if bottom_line_points is not None:
            heuristic_point = 5.71428E-7 * ((raw_gray.shape[0] * raw_gray.shape[1]) - 86100) + 0.0856
            ideal_column_lower_proportion = heuristic_point - (1.3 * 0.0127)
            ideal_column_upper_proportion = heuristic_point + (0.7 * 0.0127)
            return adjustMaskByProportionSpecial(raw_gray, column_isolation_result, contours_image, contours, ideal_column_lower_proportion, ideal_column_upper_proportion, floodfill_initial_points, bottom_line_points=bottom_line_points, top_line_points=top_line_points)
        else:
            return adjustMaskByProportion(raw_gray, column_isolation_result, contours_image, contours, IDEAL_COLUMN_LOWER_PROPORTION, IDEAL_COLUMN_UPPER_PROPORTION, floodfill_initial_points)
    
    return column_isolation_result, contours_image, contours, column_total_pixels, column_proportion

def getColumnMaskByRois(rois_img: np.ndarray, left_contour_points: list, right_contour_points: list):

    mask = np.zeros((rois_img.shape[0], rois_img.shape[1]), dtype=np.uint8)
    for point in left_contour_points:
        mask[point[0], point[1]] = WHITE_VALUE
    for point in right_contour_points:
        mask[point[0], point[1]] = WHITE_VALUE
    
    mask = floodfill(mask, (0, 0), (mask.shape[1] - 1, mask.shape[0] - 1))
    mask = completeRoisSegmentation(rois_img, mask, right_contour_points, True)
    mask = completeRoisSegmentation(rois_img, mask, left_contour_points, False)
    
    return mask

def completeRoisSegmentation(rois_img: np.ndarray, rois_segmentation_mask: np.ndarray, black_line_points: list, from_right: bool): # ya que hay algunos casos donde puede ocurrir que en ciertos ejes no se cierre tanto la linea negra como tendria que hacerlo, haciendo que se pierda parte de esa segmentacion
    
    # este metodo no se aplica sobre la lista directamente porque en los casos donde por un defecto la segmentacion de la derecha se pase a la izquierda y la de la izquierda a la derecha, el area segmentada seria muy erronea
    if from_right:
        x_movement = -1
    else:
        x_movement = 1                                                        
    for point in black_line_points:
        y, x = point
        rois_segmentation_mask[y, x] = BLACK_VALUE
        if y < rois_img.shape[0] - 1:
            x += x_movement
            while x >= 0 and x < rois_img.shape[1] and (rois_img[y, x] == [BLACK_VALUE, BLACK_VALUE, BLACK_VALUE]).all():
                rois_segmentation_mask[y, x] = BLACK_VALUE
                x += x_movement
    return rois_segmentation_mask

def getRoisSegmentation(rois_img: np.ndarray, raw_img: np.ndarray):
    rois_black_line_points_right = getRoisBlackLinePoints(rois_img, (rois_img.shape[0]-1, rois_img.shape[1]-1), True, True)
    rois_black_line_points_left = getRoisBlackLinePoints(rois_img, (rois_img.shape[0]-1, 0), False, True)
    segmented_rois = getColumnMaskByRois(rois_img, rois_black_line_points_left, rois_black_line_points_right)
    rois_isolation_result, contours_image, contours, *_ = getSegmentedColumn(segmented_rois, IRRELEVANT_AREAS_LOWER_LIMIT_PROPORTION)
    
    return rois_isolation_result, contours_image, contours
