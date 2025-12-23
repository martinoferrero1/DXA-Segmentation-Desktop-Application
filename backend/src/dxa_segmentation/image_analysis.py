import numpy
import cv2
from dxa_segmentation.consts import WHITE_VALUE, BLACK_VALUE, GRAY_VALUE, DARK_VALUE


def getColumnMetrics(column_isolation_result: numpy.ndarray):
    column_total_pixels = numpy.sum(column_isolation_result == WHITE_VALUE)
    image_total_pixels = column_isolation_result.shape[0] * column_isolation_result.shape[1]
    column_proportion = column_total_pixels / image_total_pixels
    
    return column_total_pixels, column_proportion

def discoverXLimits(contours):
    first_point = True
    x_left_limit = -1
    x_right_limit = -1
    for contour in contours:
        for point in contour:
            x_point = int(point[0][0])
            if (first_point):
                x_left_limit = x_point
                x_right_limit = x_point
                first_point = False
            elif (x_left_limit > x_point):
                x_left_limit = x_point
            elif (x_right_limit < x_point):
                x_right_limit = x_point
    return x_left_limit, x_right_limit

def discoverGridPoints(x_axis: int, img: numpy.ndarray):
    points = []
    last_point = -2 # el last point se usa para que un punto inmediatamente por debajo de uno que se acaba de encontrar no sea tenido en cuenta
    if (x_axis >= 0 and x_axis < img.shape[1]):
        for i in range(img.shape[0]):
            if ((img[i, x_axis] == [WHITE_VALUE, WHITE_VALUE, WHITE_VALUE]).all() and i != (last_point + 1)):
                points.append((i, x_axis))
                last_point = i
    return points

def paintTraveledPoint(point, img: numpy.ndarray):
    if (len(img.shape) == 3):
        img[point[0], point[1]] = [GRAY_VALUE, GRAY_VALUE, GRAY_VALUE]
    else:
        img[point[0], point[1]] = GRAY_VALUE

def calculateNextPoint(current_point: tuple, next_movement: tuple):
    return tuple(a + b for a, b in zip(current_point, next_movement))

def isValidPoint(point: tuple, img: numpy.ndarray):
    if (point[0] >= 0 and point[0] < img.shape[0] and point[1] >= 0 and point[1] < img.shape[1]):
        return True
    return False

def isExceptionCase(point: tuple, exception_especial_movement: tuple, isolated_column_img: numpy.ndarray): # corresponde a los casos donde la grilla atraviesa dos pixeles de la columna en una diagonal entre dos pixeles
    exceptional_especial_point = calculateNextPoint(point, exception_especial_movement)
    exceptional_simple_point1 = calculateNextPoint(point, (-1, 0)) # punto de arriba que siempre forma parte de algun caso exception mas alla de si se trata del eje izquierdo o derecho
    exceptional_simple_point2 = calculateNextPoint(point, (1, 0)) # punto de abajo que siempre forma parte de algun caso exception mas alla de si se trata del eje izquierdo o derecho
    if (isValidPoint(exceptional_especial_point, isolated_column_img) and isolated_column_img[exceptional_especial_point[0], exceptional_especial_point[1]] == WHITE_VALUE):
        if ((isValidPoint(exceptional_simple_point1, isolated_column_img) and isolated_column_img[exceptional_simple_point1[0], exceptional_simple_point1[1]] == WHITE_VALUE) or (isValidPoint(exceptional_simple_point2, isolated_column_img) and isolated_column_img[exceptional_simple_point2[0], exceptional_simple_point2[1]] == WHITE_VALUE)):
            return True
    return False

def discoverIntersectionPoints(point: tuple, movements: list[tuple], exception_especial_movement: tuple, traveled_pixels: list[tuple], rois_img: numpy.ndarray, isolated_column_img: numpy.ndarray, raw_img: numpy.ndarray):
    traveled_pixels.append(point)
    if (isValidPoint(point, rois_img)):
        paintTraveledPoint(point, raw_img)
        if (rois_img[point[0], point[1]] == [WHITE_VALUE, WHITE_VALUE, WHITE_VALUE]).all():
            if (isolated_column_img[point[0], point[1]] == WHITE_VALUE):
                return [point]
            else:
                if (isExceptionCase(point, exception_especial_movement, isolated_column_img)):
                    return [point]
                intersection_points = []
                for m in movements:
                    next_point = calculateNextPoint(point, m)
                    if (next_point not in traveled_pixels):
                        intersections = discoverIntersectionPoints(next_point, movements, exception_especial_movement, traveled_pixels, rois_img, isolated_column_img, raw_img)
                        if (intersections != -1):
                            intersection_points.extend(intersections)
                if (len(intersection_points) > 0):
                    return intersection_points
                return -1
        else:
            return -1
    else:
        return -1
    
def specificGridPointOutOfScale(column_starting_x_limit: int, column_finishing_x_limit: int, right_side: bool, top_side: bool, image_rois: numpy.ndarray, segmented_image: numpy.ndarray):
    if right_side:
        increment = -1
        finish_point = column_finishing_x_limit - 1 # ya que en el for sino no se recorreria el punto que esta a la altura del limite en el eje x, pero puede llegar a pasar que la grilla por un error corte en un punto a esa altura
    else:
        increment = 1
        finish_point = column_finishing_x_limit + 1 # ya que en el for sino no se recorreria el punto que esta a la altura del limite en el eje x, pero puede llegar a pasar que la grilla por un error corte en un punto a esa altura
    if top_side:
        y_value = 0
    else:
        y_value = image_rois.shape[0] - 1
    for i in range(column_starting_x_limit, finish_point, increment):
        if (image_rois[y_value, i] == [WHITE_VALUE, WHITE_VALUE, WHITE_VALUE]).all():
            return (y_value, i)
        elif (segmented_image[y_value, i] == WHITE_VALUE):
            return -1
    return -1

def completeSegmentationForSide(x1: int, x2: int, top_side: bool, contours_img: numpy.ndarray):
    if top_side:
        y = 0
    else:
        y = contours_img.shape[0] - 1

    total_column_points = 0
    for i in range (x1, x2 + 1):
        if (contours_img[y, i] == WHITE_VALUE):
            total_column_points += 1
    if (total_column_points >= 2): #habria que tener en cuenta otro valor que permita determinar o asumir si el tope o la base de la columna estan completos
        return True
    else:
        return False

def gridPointsOutOfScale(x_limit_left: int, x_limit_right: int, image_rois: numpy.ndarray, contours_img: numpy.ndarray, nombre: str = None):
    heigh = image_rois.shape[0]
    width = image_rois.shape[1]
    points_out_of_scale = [-1, -1, -1, -1] # el orden es grilla superior izquierda, inferior izquierda, superior derecha e inferior derecha
    if (heigh == contours_img.shape[0] and width == contours_img.shape[1]):
        if (x_limit_left < 0 or x_limit_left >= width or x_limit_right < 0 or x_limit_right >= width):
            return points_out_of_scale
        if (completeSegmentationForSide(x_limit_left, x_limit_right, True, contours_img)):
            points_out_of_scale[0] = specificGridPointOutOfScale(x_limit_left, x_limit_right, False, True, image_rois, contours_img)
            points_out_of_scale[2] = specificGridPointOutOfScale(x_limit_right, x_limit_left, True, True, image_rois, contours_img)
        if (completeSegmentationForSide(x_limit_left, x_limit_right, False, contours_img)):
            points_out_of_scale[1] = specificGridPointOutOfScale(x_limit_left, x_limit_right, False, False, image_rois, contours_img)
            points_out_of_scale[3] = specificGridPointOutOfScale(x_limit_right, x_limit_left, True, False, image_rois, contours_img)
    else:
        raise ValueError("Las dimensiones de la imagen ROIs y la imagen de contornos no coinciden")
    return points_out_of_scale

def getGridPoints(x1: int, x2: int, rois_img: numpy.ndarray, contours_image: numpy.ndarray, name: str = None):
    
    left_grid_points = discoverGridPoints(x1-1, rois_img)
    right_grid_points = discoverGridPoints(x2+1, rois_img)

    grid_points_out_of_scale = gridPointsOutOfScale(x1, x2, rois_img, contours_image, name)
    
    for g in range(4):
        if (grid_points_out_of_scale[g] != -1):
            if (g == 0 or g == 1):
                left_grid_points.append(grid_points_out_of_scale[g])
            else:
                right_grid_points.append(grid_points_out_of_scale[g])
    return left_grid_points, right_grid_points

def getIntersectionPoints(grid_points: list[tuple], movements: list[tuple], exception_especial_movement: tuple, rois_img: numpy.ndarray, contours_img: numpy.ndarray, raw_img: numpy.ndarray):
    raw_copy_img = numpy.copy(raw_img)
    intersection_points = []
    for point in grid_points:
        new_intersections = discoverIntersectionPoints(point, movements, exception_especial_movement, [], rois_img, contours_img, raw_copy_img)
        if (new_intersections != -1):
            intersection_points = list(set(intersection_points + new_intersections))    
    intersection_points = sorted(intersection_points, key=lambda x: x[0])

    return intersection_points, raw_copy_img

def getIrrelevantAreasMask(floodfill_img: numpy.ndarray, lowest_areas_proportion: float):
    num_labels1, labels1, stats1, _ = cv2.connectedComponentsWithStats(floodfill_img, connectivity=8)
    irrelevant_areas_mask = numpy.zeros_like(floodfill_img)

    for j in range(1, num_labels1):  # comienza en 1 para ignorar el fondo
        area = stats1[j, cv2.CC_STAT_AREA]
        proportion_area = area / (floodfill_img.shape[0] * floodfill_img.shape[1])
        if proportion_area < lowest_areas_proportion: # TENGO QUE MODIFICAR ESTE VALOR POR UNA CONSTANTE CALCULADA A PARTIR DE LAS DIMENSIONES DE LA IMAGEN
            component_mask = numpy.zeros_like(labels1, dtype=numpy.uint8)
            component_mask[labels1 == j] = WHITE_VALUE  # para crear la máscara del componente 'j'
            irrelevant_areas_mask = cv2.bitwise_or(irrelevant_areas_mask, component_mask)
    
    return irrelevant_areas_mask

def getNeighbors(pos: tuple, complete: bool, x_size: int, y_size: int):
    
    y, x = pos
    neighbors = {
        'left': (y, x - 1) if x > 0 else None,
        'right': (y, x + 1) if x < x_size - 1 else None,
        'up': (y - 1, x) if y > 0 else None,
        'down': (y + 1, x) if y < y_size - 2 else None # de esta forma, no se permite volver a la base por ningun camino (lo que se puede es retroceder eliminando pixeles del camino parcial)
    }

    if complete:
        diagonals = {
            'up_left': (y - 1, x - 1) if y > 0 and x > 0 else None,
            'up_right': (y - 1, x + 1) if y > 0 and x < x_size - 1 else None,
            'down_left': (y + 1, x - 1) if y < y_size - 1 and x > 0 else None,
            'down_right': (y + 1, x + 1) if y < y_size - 1 and x < x_size - 1 else None
        }

        neighbors.update(diagonals)

    return neighbors

def isDarkZone(rois_img: numpy.ndarray, x: int, y: int):
    
    neighbors = getNeighbors((y, x), True, rois_img.shape[1], rois_img.shape[0])
    for neighbor_pixel in neighbors.values():
        if neighbor_pixel is not None:
            ny, nx = neighbor_pixel
            if (rois_img[ny, nx] > DARK_VALUE).any():
                return False
            
    return True

def findNextContourPixel(rois_img: numpy.ndarray, color: int, priority: list, neighbors: dict, visited: list, rois_contour_pixels: list):
    for direction in priority:
        if neighbors[direction] is not None:
            ny, nx = neighbors[direction]
            if (ny, nx) not in visited:
                pixel = rois_img[ny, nx]
                if (pixel == [color, color, color]).all():
                    rois_contour_pixels.append((ny, nx))
                    return True
    
    return False

def hasWhitePixelNear(rois_img: numpy.ndarray, x: int, y: int):
    
    neighbors = getNeighbors((y, x), True, rois_img.shape[1], rois_img.shape[0])
    for neighbor_pixel in neighbors.values():
        if neighbor_pixel is not None:
            y, x = neighbor_pixel
            if (rois_img[y, x] == [WHITE_VALUE, WHITE_VALUE, WHITE_VALUE]).all():
                return True
            
    return False


def updateContinuousWhitePixelsCount(rois_img: numpy.ndarray, x: int, y: int, actual_count: int, forward: bool):

    if forward and hasWhitePixelNear(rois_img, x, y):
        if actual_count < 0:
            return 1
        else:
            return actual_count + 1
    elif forward:
        return actual_count - 1
    elif hasWhitePixelNear(rois_img, x, y):
        return actual_count - 1
    else:
        return actual_count + 1
    
def remove_points_from_bottom(black_line_points: list, y_bottom: int):

    last_point_index = -1
    for i, point in enumerate(black_line_points):
        if point[0] == y_bottom:
            last_point_index = i

    new_list = [p for i, p in enumerate(black_line_points) if p[0] != y_bottom or i == last_point_index]
    
    return new_list

def getRoisBlackLinePoints(rois_img: numpy.ndarray, start: tuple, from_right: bool, from_bottom: bool):

    if from_right:
        default_direction = 'left'
    else:
        default_direction = 'right'
    visited = set()
    rois_contour_pixels = [start] # la segunda posicion indica la cantidad de pixeles blancos continuos hasta el momento para ese pixel
    continuous_white_pixels = 0
    valid_movement = True
    if from_right and from_bottom:
        priority = ['left', 'up', 'right', 'down']
    elif not from_right and from_bottom:
        priority = ['right', 'up', 'left', 'down']
    elif from_right and not from_bottom:
        priority = ['left', 'down', 'right', 'up']
    else:
        priority = ['right', 'down', 'left', 'up']

    while rois_contour_pixels:
        y, x = rois_contour_pixels[-1]
        if valid_movement:
            visited.add((y, x))
            if (y < rois_img.shape[0] - 1):
                continuous_white_pixels = updateContinuousWhitePixelsCount(rois_img, x, y, continuous_white_pixels, True)

        if (0 < y < rois_img.shape[0] - 1 and isDarkZone(rois_img, x, y)):
            rois_contour_pixels.pop()
            valid_movement = False
            continuous_white_pixels = updateContinuousWhitePixelsCount(rois_img, x, y, continuous_white_pixels, False)
            continue
        
        neighbors = getNeighbors((y, x), False, rois_img.shape[1], rois_img.shape[0])
        
        if (from_bottom and y == 0) or (not from_bottom and y == rois_img.shape[0] - 1):
            if (neighbors[default_direction] is not None):
                    ny, nx = neighbors[default_direction]
                    if (ny, nx) not in visited and (rois_img[ny, nx] == [BLACK_VALUE, BLACK_VALUE, BLACK_VALUE]).all():
                        rois_contour_pixels.append((ny, nx))
                        continue
            break # finaliza la busqueda ya que se llego al otro extremo en y, por eso ni siquiera es necesario setear valid_movement en True

        
        valid_movement = findNextContourPixel(rois_img, BLACK_VALUE, priority, neighbors, visited, rois_contour_pixels)
        

        if not valid_movement and continuous_white_pixels < 9:
            valid_movement = findNextContourPixel(rois_img, WHITE_VALUE, priority, neighbors, visited, rois_contour_pixels)

        if not valid_movement:
            if (from_bottom and y == rois_img.shape[0] - 1) or (not from_bottom and y == 0):
                if (neighbors[default_direction] is not None):
                    ny, nx = neighbors[default_direction]
                    if (ny, nx) not in visited:
                        rois_contour_pixels.append((ny, nx)) # no importa que haya pixeles continuos blancos en la base de la imagen por eso no se pregunta por el color del pixel
                        valid_movement = True
                        continue
            rois_contour_pixels.pop()
            if (y < rois_img.shape[0] - 1):
                continuous_white_pixels = updateContinuousWhitePixelsCount(rois_img, x, y, continuous_white_pixels, False)
    
    rois_contour_pixels = remove_points_from_bottom(rois_contour_pixels, rois_img.shape[0] - 1)

    return rois_contour_pixels