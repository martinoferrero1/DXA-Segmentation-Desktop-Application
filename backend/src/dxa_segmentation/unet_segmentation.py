import os
import sys
import numpy as np
import torch
from torch import nn
from dxa_segmentation.segmentation import getSegmentedColumn
from dxa_segmentation.column_mask import floodfill
from dxa_segmentation.consts import IRRELEVANT_AREAS_LOWER_LIMIT_PROPORTION, CROSS_ENTROPY, BCE, BCE_LOGITS, DICE_FOCAL, DICE_FOCAL_LOGITS, TRANSPOSE_UPSAMPLING, MODELS_PATH

class Conv_3_k(nn.Module):
    def __init__(self, channels_in, channels_out):
        super().__init__()
        self.conv1 = nn.Conv2d(channels_in, channels_out, kernel_size=3, stride=1, padding=1)
    def forward(self, x):
        return self.conv1(x)

class Double_Conv(nn.Module):
    '''
    Double convolution block for U-Net
    '''
    def __init__(self, channels_in, channels_out):
        super().__init__()
        self.double_conv = nn.Sequential(
                            Conv_3_k(channels_in, channels_out),
                            nn.BatchNorm2d(channels_out),
                            nn.ReLU(),
                            nn.Dropout2d(0.3), # Dropout de probabilidad de 0.3. Se utiliza el Dropout2d y no el Dropout normal ya que este está diseñado para trabajar con capas convolucionales, desactivando canales completos en vez de neuronas individuales
            
                            Conv_3_k(channels_out, channels_out),
                            nn.BatchNorm2d(channels_out),
                            nn.ReLU(),
                            nn.Dropout2d(0.3), # Dropout de probabilidad de 0.3. Se utiliza el Dropout2d y no el Dropout normal ya que este está diseñado para trabajar con capas convolucionales, desactivando canales completos en vez de neuronas individuales
                            )
    def forward(self, x):
        return self.double_conv(x)
    
class Down_Conv(nn.Module):
    '''
    Down convolution part
    '''
    def __init__(self, channels_in, channels_out):
        super().__init__()
        self.encoder = nn.Sequential(
                        nn.MaxPool2d(2,2),
                        Double_Conv(channels_in, channels_out)
                        )
    def forward(self, x):
        return self.encoder(x)
    
class Up_Conv(nn.Module):
    '''
    Up convolution part
    '''
    def __init__(self,channels_in, channels_out, upsampling_type):
        super().__init__()
        if upsampling_type == TRANSPOSE_UPSAMPLING:
            self.upsample_layer = nn.ConvTranspose2d(
                            channels_in,
                            channels_in // 2,
                            kernel_size=2,
                            stride=2
                            )
        else:
            self.upsample_layer = nn.Sequential(
                            nn.Upsample(scale_factor=2, mode='bicubic'),
                            nn.Conv2d(channels_in, channels_in//2, kernel_size=1, stride=1)
                            )
        self.decoder = Double_Conv(channels_in, channels_out)
    
    def forward(self, x1, x2):
        '''
        x1 - upsampled volume
        x2 - volume from down sample to concatenate
        '''
        x1 = self.upsample_layer(x1)
        x = torch.cat([x2, x1],dim=1)
        return self.decoder(x)
    
class UNET(nn.Module):
    '''
    UNET model
    '''
    def __init__(self, channels_in, channels, num_classes, upsampling_type):
        super().__init__()
        self.first_conv = Double_Conv(channels_in, channels) # filtros iniciales, input shape x input shape
        self.down_conv1 = Down_Conv(channels, 2*channels) # 2 . filtros iniciales, (input shape / 2) x (input shape / 2)
        self.down_conv2 = Down_Conv(2*channels, 4*channels) # 4 . filtros iniciales, (input shape / 4) x (input shape / 4)
        self.down_conv3 = Down_Conv(4*channels, 8*channels) # 8 . filtros iniciales, (input shape / 8) x (input shape / 8)
        
        self.middle_conv = Down_Conv(8*channels, 16*channels) # 16 . filtros iniciales, (input shape / 16) x (input shape / 16)
        
        self.up_conv1 = Up_Conv(16*channels, 8*channels, upsampling_type) # 8 . filtros iniciales, (input shape / 8) x (input shape / 8)
        self.up_conv2 = Up_Conv(8*channels, 4*channels, upsampling_type) # 4 . filtros iniciales, (input shape / 4) x (input shape / 4)
        self.up_conv3 = Up_Conv(4*channels, 2*channels, upsampling_type) # 2 . filtros iniciales, (input shape / 2) x (input shape / 2)
        self.up_conv4 = Up_Conv(2*channels, channels, upsampling_type) # filtros iniciales, input shape x input shape
        
        self.last_conv = nn.Conv2d(channels, num_classes, kernel_size=1, stride=1)
        
    def forward(self, x):
        x1 = self.first_conv(x)
        x2 = self.down_conv1(x1)
        x3 = self.down_conv2(x2)
        x4 = self.down_conv3(x3)
        
        x5 = self.middle_conv(x4)
        
        u1 = self.up_conv1(x5, x4)
        u2 = self.up_conv2(u1, x3)
        u3 = self.up_conv3(u2, x2)
        u4 = self.up_conv4(u3, x1)
        
        return self.last_conv(u4)

def get_prediction_mask(prediction, masks_pos_processing, loss_type): # aca le permito tambien procesar la salida en caso de que sea la salida de un modelo de los primeros que usaban cross entropy normal con salida de 2 canales

    # Procesar predicción según el tipo de pérdida
    with torch.no_grad():
        if loss_type == CROSS_ENTROPY:
            # predicción: [1, C, H, W], C > 1
            pred_mask = torch.argmax(prediction, dim=1).float()
        elif loss_type in (BCE_LOGITS, DICE_FOCAL_LOGITS):
            pred_mask = torch.sigmoid(prediction)
            pred_mask = (pred_mask > 0.5).float()
        elif loss_type in (BCE, DICE_FOCAL):
            pred_mask = (prediction > 0.5).float()
        else:
            raise ValueError("Unknown loss type: {}".format(loss_type))

    mask = pred_mask[0].cpu().numpy()
    mask = np.squeeze(mask)
    mask = (mask > 0).astype(np.uint8) * 255
    if masks_pos_processing:
        mask = pos_processing_mask(mask)
    return mask

def pos_processing_mask(mask_img):
    floodfill_img = floodfill(mask_img, (0, 0), (mask_img.shape[1] - 1, mask_img.shape[0] - 1))
    pos_processed_mask, *_ = getSegmentedColumn(floodfill_img, IRRELEVANT_AREAS_LOWER_LIMIT_PROPORTION)

    return pos_processed_mask

def get_models_resource_path():
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS # este es el caso de que se este ejecutando la app empaquetada en produccion
    else:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, MODELS_PATH)

