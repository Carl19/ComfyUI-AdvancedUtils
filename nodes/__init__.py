"""
节点集合模块
"""

from .image_link_extractor import ImageLinkExtractorNode

# 节点类映射
NODE_CLASS_MAPPINGS = {
    "AdvancedUtils_ImageLinkExtractor": ImageLinkExtractorNode,
    # 以后添加更多节点...
    # "AdvancedUtils_TextProcessor": TextProcessorNode,
    # "AdvancedUtils_FileManager": FileManagerNode,
}

# 节点显示名称映射
NODE_DISPLAY_NAME_MAPPINGS = {
    "AdvancedUtils_ImageLinkExtractor": "🔗 图片链接提取器",
    # 以后添加更多节点显示名...
}

print(f"📦 加载了 {len(NODE_CLASS_MAPPINGS)} 个高级工具节点")
