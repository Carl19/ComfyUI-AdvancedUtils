"""
通用工具类
"""

import requests
import torch
import numpy as np
from PIL import Image

class NetworkUtils:
    """网络工具类"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
    
    def download_image(self, url, timeout=15):
        """下载图片数据"""
        response = requests.get(url, headers=self.headers, timeout=timeout, stream=True)
        response.raise_for_status()
        return response.content

class ImageProcessor:
    """图片处理工具类"""
    
    def process_image(self, img):
        """处理单张图片"""
        # 转换为RGB
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # 转换为tensor（保持原始尺寸）
        img_array = np.array(img, dtype=np.float32) / 255.0
        return img_array
    
    def stack_images(self, images):
        """堆叠图片列表"""
        if len(images) == 1:
            return torch.from_numpy(images[0]).unsqueeze(0)
        
        # 对于多张不同尺寸的图片，返回第一张作为预览
        return torch.from_numpy(images[0]).unsqueeze(0)
    
    def create_placeholder_image(self, width=512, height=512):
        """创建占位图"""
        img = np.full((1, height, width, 3), 0.7, dtype=np.float32)
        return torch.from_numpy(img)
    
    def create_error_image(self, width=512, height=512):
        """创建错误图片"""
        img = np.ones((height, width, 3), dtype=np.float32)
        img[:, :, 0] = 0.9  # 红色调
        img[:, :, 1] = 0.3
        img[:, :, 2] = 0.3
        return img
