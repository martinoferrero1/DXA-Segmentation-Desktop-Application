import numpy as npy
import cv2 as cv

from dxa_segmentation.consts import WHITE_VALUE, BLACK_VALUE

#flood fill
def floodfill(img: npy.ndarray, ff_point_1: tuple, ff_point_2: tuple):
      #mitad izquierda
      h, w = img.shape[:2]
      im_floodfill_i = img.copy()
      mask = npy.zeros((h+2, w+2), npy.uint8)
      cv.floodFill(im_floodfill_i, mask, ff_point_1, WHITE_VALUE);

      #mitad derecha
      im_floodfill_d = img.copy()
      mask = npy.zeros((h+2, w+2), npy.uint8)
      cv.floodFill(im_floodfill_d, mask, ff_point_2, WHITE_VALUE);

      #nos quedamos con los agujeros -> lo que tienen distinto se hace blanco
      im_floodfill = cv.bitwise_or(im_floodfill_i,im_floodfill_d)

      #invertimos
      im_floodfill_inv = cv.bitwise_not(im_floodfill)

      #superponemos
      return (im_floodfill_inv | img)

#opening
def opening(img):
      kernel = npy.ones((3,3), npy.uint8)
      return (cv.morphologyEx(img, cv.MORPH_OPEN, kernel,iterations=2))

def contoursDetection(binary_img): # alternativa usando la deteccion de contornos con Canny y findContours
      img = binary_img.copy()
      bordes = cv.Canny(img, threshold1=50, threshold2=150)
      contornos, _ = cv.findContours(bordes, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)
      imagen_contornos = npy.zeros_like(img)
      cv.drawContours(imagen_contornos, contornos, -1, (WHITE_VALUE, WHITE_VALUE, WHITE_VALUE), 1)
      return imagen_contornos

#floodfill + morphology (opening) + threshold
def ffMorph (raw_gray: npy.ndarray, ff_point_1: tuple, ff_point_2: tuple):
      
      ret, thresh = cv.threshold(raw_gray,BLACK_VALUE,WHITE_VALUE,cv.THRESH_BINARY+cv.THRESH_OTSU)
      ff = floodfill(thresh, ff_point_1, ff_point_2)
      openm = opening(ff)
      tg = (cv.adaptiveThreshold(openm,WHITE_VALUE,cv.ADAPTIVE_THRESH_GAUSSIAN_C,cv.THRESH_BINARY,3,2))
      return cv.bitwise_not(tg), ff, ret