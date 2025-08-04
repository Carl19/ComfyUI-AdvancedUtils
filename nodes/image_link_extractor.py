import re
import requests
from PIL import Image
import torch
import numpy as np
from io import BytesIO
import traceback
from ..utils.common import ImageProcessor, NetworkUtils

class ImageLinkExtractorNode:
    """
    高级图片链接提取器节点
    支持从文本中提取多种格式的图片链接并提供原图尺寸预览
    """
    
    def __init__(self):
        self.image_processor = ImageProcessor()
        self.network_utils = NetworkUtils()
    
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text": ("STRING", {
                    "multiline": True,
                    "default": "请输入包含图片链接的文本...\n支持格式：\n1. Markdown: ![描述](URL)\n2. HTML: <img src=\"URL\">\n3. 直接链接: https://example.com/image.jpg",
                    "placeholder": "在此粘贴包含图片链接的文本"
                }),
                "enable_preview": ("BOOLEAN", {
                    "default": True,
                    "label_on": "启用预览",
                    "label_off": "仅提取链接"
                }),
                "max_images": ("INT", {
                    "default": 5,
                    "min": 1,
                    "max": 50,
                    "step": 1,
                    "display": "number"
                })
            },
            "optional": {
                "timeout_seconds": ("INT", {
                    "default": 15,
                    "min": 5,
                    "max": 60,
                    "step": 5,
                    "display": "number"
                }),
                "filter_by_size": ("BOOLEAN", {
                    "default": False,
                    "label_on": "过滤小图",
                    "label_off": "不过滤"
                })
            }
        }
    
    RETURN_TYPES = ("STRING", "IMAGE", "STRING", "STRING")
    RETURN_NAMES = ("提取的链接", "预览图片", "详细日志", "统计信息")
    FUNCTION = "extract_and_preview_images"
    CATEGORY = "AdvancedUtils"
    DESCRIPTION = "从文本中智能提取图片链接，支持多种格式，保持原图尺寸"
    OUTPUT_NODE = False

    def extract_and_preview_images(self, text, enable_preview=True, max_images=5, timeout_seconds=15, filter_by_size=False):
        """
        主要提取功能
        """
        try:
            extraction_log = ["🔍 ComfyUI高级工具集 - 图片链接提取器"]
            extraction_log.append("=" * 50)
            
            # 第一步：提取链接
            extracted_urls = self._extract_image_urls(text, max_images, extraction_log)
            
            if not extracted_urls:
                extraction_log.append("❌ 未发现任何图片链接")
                placeholder = self.image_processor.create_placeholder_image()
                return (
                    "未找到图片链接", 
                    placeholder, 
                    "\n".join(extraction_log),
                    "提取结果: 0个链接"
                )
            
            # 第二步：预览图片
            preview_images = None
            image_stats = []
            
            if enable_preview:
                preview_images, image_stats = self._download_and_preview_images(
                    extracted_urls, timeout_seconds, filter_by_size, extraction_log
                )
            else:
                preview_images = self.image_processor.create_placeholder_image()
                extraction_log.append("📷 预览功能已禁用")
            
            # 第三步：生成结果
            urls_result = "\n".join(extracted_urls)
            log_result = "\n".join(extraction_log)
            stats_result = self._generate_statistics(extracted_urls, image_stats)
            
            return (urls_result, preview_images, log_result, stats_result)
            
        except Exception as e:
            error_msg = f"❌ 处理过程发生错误: {str(e)}\n{traceback.format_exc()}"
            placeholder = self.image_processor.create_placeholder_image()
            return ("处理失败", placeholder, error_msg, "错误状态")
    
    def _extract_image_urls(self, text, max_images, log):
        """提取图片URL"""
        patterns = [
            # Markdown格式
            (r'!\[([^\]]*)\]\(([^)]+)\)', "Markdown格式", lambda m: m[1] if isinstance(m, tuple) else m),
            # HTML img标签
            (r'<img[^>]*src=["\']([^"\']+)["\'][^>]*>', "HTML标签", lambda m: m),
            # 直接链接
            (r'https?://[^\s<>"]+\.(?:jpg|jpeg|png|gif|bmp|webp|svg)(?:\?[^\s<>"]*)?', "直接链接", lambda m: m),
        ]
        
        extracted_urls = []
        log.append("🔍 开始链接提取...")
        
        for pattern, name, processor in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE | re.MULTILINE)
            urls = [processor(match) for match in matches]
            
            for url in urls:
                if url and url not in extracted_urls and len(extracted_urls) < max_images:
                    extracted_urls.append(url)
                    log.append(f"✅ [{name}] 发现: {url[:60]}...")
        
        log.append(f"📊 共发现 {len(extracted_urls)} 个唯一链接")
        return extracted_urls
    
    def _download_and_preview_images(self, urls, timeout, filter_size, log):
        """下载并处理预览图片"""
        images = []
        stats = []
        
        log.append("🌐 开始下载图片...")
        
        for i, url in enumerate(urls, 1):
            try:
                log.append(f"⬇️ 正在下载 {i}/{len(urls)}: {url[:50]}...")
                
                # 下载图片
                img_data = self.network_utils.download_image(url, timeout)
                img = Image.open(BytesIO(img_data))
                
                # 记录统计信息
                stat = {
                    'url': url,
                    'size': img.size,
                    'mode': img.mode,
                    'format': img.format
                }
                stats.append(stat)
                
                # 尺寸过滤
                if filter_size and (img.width < 100 or img.height < 100):
                    log.append(f"⚠️ 跳过小图片: {img.width}x{img.height}")
                    continue
                
                # 处理图片
                processed_img = self.image_processor.process_image(img)
                images.append(processed_img)
                
                log.append(f"✅ 成功加载: {img.width}x{img.height} ({img.mode})")
                
            except Exception as e:
                log.append(f"❌ 下载失败: {str(e)}")
                # 添加错误占位图
                error_img = self.image_processor.create_error_image()
                images.append(error_img)
        
        if images:
            result_tensor = self.image_processor.stack_images(images)
            log.append(f"🖼️ 成功处理 {len(images)} 张图片")
            return result_tensor, stats
        else:
            placeholder = self.image_processor.create_placeholder_image()
            return placeholder, stats
    
    def _generate_statistics(self, urls, image_stats):
        """生成统计信息"""
        total_urls = len(urls)
        successful_downloads = len([s for s in image_stats if 'size' in s])
        
        stats = [
            f"📊 提取统计",
            f"总链接数: {total_urls}",
            f"成功下载: {successful_downloads}",
            f"失败数量: {total_urls - successful_downloads}",
        ]
        
        if image_stats:
            sizes = [f"{s['size'][0]}x{s['size'][1]}" for s in image_stats if 'size' in s]
            formats = [s.get('format', 'Unknown') for s in image_stats]
            stats.extend([
                f"图片尺寸: {', '.join(sizes)}",
                f"图片格式: {', '.join(set(formats))}"
            ])
        
        return "\n".join(stats)
