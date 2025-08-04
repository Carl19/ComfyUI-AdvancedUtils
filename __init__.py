"""
ComfyUI 高级工具集插件
Advanced Utils Plugin for ComfyUI

包含多种实用工具节点：
- 图片链接提取器
- [更多功能待添加...]
"""

from .nodes import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS

# 插件信息
__version__ = "1.0.0"
__author__ = "Your Company"
__description__ = "ComfyUI高级工具集 - 提供多种实用功能"

# 导出节点映射
__all__ = ['NODE_CLASS_MAPPINGS', 'NODE_DISPLAY_NAME_MAPPINGS']

# Web目录
WEB_DIRECTORY = "./web"

print(f"🚀 ComfyUI-AdvancedUtils v{__version__} 加载成功！")
