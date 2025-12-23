import numpy

from dxa_segmentation.consts import WHITE_VALUE, BLACK_VALUE


def bresenhamLine(x0, y0, x1, y1): # devuelve una lista de puntos que forman la línea entre dos puntos (x0, y0) y (x1, y1) usando el algoritmo de Bresenham
    
    points = []
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy

    while True:
        points.append((y0, x0))  # añade el punto actual
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy
    return points

def extendLine(x0, y0, slope, width, height): # extiende la línea hacia el borde izquierdo (x=0) y el borde derecho (x=width-1) de la imagen
    # extender hacia la izquierda (x=0)
    y_left = y0 - int(slope * x0)  # calcular el y para x=0
    y_left = max(0, min(y_left, height - 1))  # asegurar que y esté dentro de los límites de la imagen
    left_points = bresenhamLine(0, y_left, x0, y0)

    # extender hacia la derecha (x=width-1)
    y_right = y0 + int(slope * (width - 1 - x0))  # calcular el y para x=width-1
    y_right = max(0, min(y_right, height - 1))  # asegurar que y esté dentro de los límites de la imagen
    right_points = bresenhamLine(x0, y0, width - 1, y_right)

    return left_points + right_points[1:]  # Se concatenan las dos partes, evitando duplicados

def getExtendedLinePoints(p1: tuple, p2: tuple, width: int, height: int):
    # line_points = bresenhamLine(p1[1], p1[0], p2[1], p2[0])
    # calcular la pendiente (slope)
    slope = (p2[0] - p1[0]) / (p2[1] - p1[1]) if (p2[1] - p1[1]) != 0 else 0
    # extender la línea desde el punto más izquierdo hasta x=0 y desde el punto más derecho hasta x=width-1
    extended_points = extendLine(min(p1[1], p2[1]), p1[0] if p1[1] < p2[1] else p2[0], slope, width, height)
    return extended_points

def drawDividingLine(line_points: list[tuple], img: numpy.ndarray, line_color: int | list = WHITE_VALUE):

    divided_img = numpy.copy(img)
    for point in line_points:
        divided_img[point[0], point[1]] = line_color
    
    return divided_img

def cropImage(top_line_points: list[tuple], bottom_line_points: list[tuple], img: numpy.ndarray):

    cropped_img = numpy.copy(img)
    for point in top_line_points:
        upperPixelsBlack(point[1], point[0], cropped_img, True)
    
    for point in bottom_line_points:
        lowerPixelsBlack(point[1], point[0], cropped_img, True)

    return cropped_img

def upperPixelsBlack(x_value: int, y_value, image: numpy.ndarray, black_limits: bool): # setea en negro todos los pixeles por encima del limite de la vertebra
    
    if black_limits == False:
        y_value -= 1  # si la linea divisoria de la grilla no tiene que ser eliminada
    while y_value >= 0:
        image[y_value, x_value] = BLACK_VALUE
        y_value -= 1

def lowerPixelsBlack(x_value: int, y_value, image: numpy.ndarray, black_limits: bool): # setea en negro todos los pixeles por debajo del limite de la vertebra
    
    if black_limits == False:
        y_value += 1  # si la linea divisoria de la grilla no tiene que ser eliminada
    while y_value < image.shape[0]:
        image[y_value, x_value] = BLACK_VALUE
        y_value += 1

def cropImageSpecial(top_line_points: list[tuple], bottom_line_points: list[tuple], img: numpy.ndarray): # el crop image special recorta L1-L4 y deja la zona externa

    cropped_img = numpy.copy(img)
    for point in top_line_points:
        lowerPixelsBlackSpecial(point[1], point[0], cropped_img, True, bottom_line_points)
    
    for point in bottom_line_points:
        upperPixelsBlackSpecial(point[1], point[0], cropped_img, True, top_line_points)

    return cropped_img

def upperPixelsBlackSpecial(x_value: int, y_value, image: numpy.ndarray, black_limits: bool, line_points): # setea en negro todos los pixeles por encima del limite de la vertebra
    
    if black_limits == False:
        y_value -= 1  # si la linea divisoria de la grilla no tiene que ser eliminada
    while y_value >= 0 and (y_value, x_value) not in line_points:
        image[y_value, x_value] = BLACK_VALUE
        y_value -= 1

def lowerPixelsBlackSpecial(x_value: int, y_value, image: numpy.ndarray, black_limits: bool, line_points): # setea en negro todos los pixeles por debajo del limite de la vertebra
    
    if black_limits == False:
        y_value += 1  # si la linea divisoria de la grilla no tiene que ser eliminada
    while y_value < image.shape[0] and (y_value, x_value) not in line_points:
        image[y_value, x_value] = BLACK_VALUE
        y_value += 1