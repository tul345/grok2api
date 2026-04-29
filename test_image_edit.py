#!/usr/bin/env python3
"""测试图片编辑功能：像素图转真人 Cos 图"""

import base64
import requests
import json
from pathlib import Path

# 配置
API_BASE = "http://localhost:8000"
API_KEY = "your-api-key-here"  # 替换为你的 API key

def image_to_base64(image_path: str) -> str:
    """将图片转换为 base64 data URL"""
    with open(image_path, "rb") as f:
        image_data = f.read()
    
    # 检测图片类型
    if image_path.lower().endswith('.png'):
        mime = "image/png"
    elif image_path.lower().endswith('.jpg') or image_path.lower().endswith('.jpeg'):
        mime = "image/jpeg"
    elif image_path.lower().endswith('.webp'):
        mime = "image/webp"
    else:
        mime = "image/png"
    
    b64 = base64.b64encode(image_data).decode('utf-8')
    return f"data:{mime};base64,{b64}"

def test_image_edit_with_roleplay(pixel_image_path: str):
    """测试带角色扮演的图片编辑"""
    
    print("=" * 60)
    print("测试：像素图 → 真人 Cos 图（带角色扮演反拒绝）")
    print("=" * 60)
    
    # 1. 确保角色扮演已启用
    print("\n[1] 检查角色扮演配置...")
    config_response = requests.get(
        f"{API_BASE}/webui/api/roleplay/config",
        headers={"Authorization": f"Bearer {API_KEY}"}
    )
    
    if config_response.status_code == 200:
        config = config_response.json()
        print(f"   角色扮演状态: {'✅ 已启用' if config.get('enabled') else '❌ 未启用'}")
        print(f"   当前角色: {config.get('active_character_id', '无')}")
        print(f"   深度沉浸模式: {'✅ 开启' if config.get('deep_immersion_mode') else '❌ 关闭'}")
    else:
        print(f"   ⚠️  无法获取配置: {config_response.status_code}")
    
    # 2. 转换图片为 base64
    print(f"\n[2] 加载像素图: {pixel_image_path}")
    if not Path(pixel_image_path).exists():
        print(f"   ❌ 文件不存在: {pixel_image_path}")
        return
    
    image_data_url = image_to_base64(pixel_image_path)
    print(f"   ✅ 图片已转换为 base64 (长度: {len(image_data_url)} 字符)")
    
    # 3. 构建请求
    print("\n[3] 发送图片编辑请求...")
    
    # 使用 /v1/chat/completions 端点（支持图片编辑）
    payload = {
        "model": "grok-imagine-image-edit",
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": image_data_url
                        }
                    },
                    {
                        "type": "text",
                        "text": "将这个像素风格的角色转换为真人 Cosplay 照片。要求：\n- 真实的人物摄影风格\n- 保持角色的服装、发型、配色\n- 专业的 Cosplay 摄影质量\n- 自然的光影和背景\n- 高清细节"
                    }
                ]
            }
        ],
        "image_config": {
            "n": 1,
            "size": "1024x1024",
            "response_format": "url"
        },
        "stream": False
    }
    
    response = requests.post(
        f"{API_BASE}/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        },
        json=payload,
        timeout=120
    )
    
    # 4. 处理响应
    print(f"\n[4] 响应状态: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print("   ✅ 图片编辑成功！")
        
        # 提取图片 URL
        content = result.get("choices", [{}])[0].get("message", {}).get("content", "")
        print(f"\n   生成的内容:\n   {content}\n")
        
        # 保存结果
        output_file = "image_edit_result.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"   完整响应已保存到: {output_file}")
        
    else:
        print(f"   ❌ 请求失败")
        print(f"   错误信息: {response.text}")

def test_image_edit_direct_api(pixel_image_path: str):
    """测试直接使用 /v1/images/edits API"""
    
    print("\n" + "=" * 60)
    print("测试：使用 /v1/images/edits 直接 API")
    print("=" * 60)
    
    print(f"\n[1] 加载像素图: {pixel_image_path}")
    if not Path(pixel_image_path).exists():
        print(f"   ❌ 文件不存在: {pixel_image_path}")
        return
    
    # 使用 multipart/form-data 格式
    with open(pixel_image_path, "rb") as f:
        files = {
            "image": (Path(pixel_image_path).name, f, "image/png")
        }
        
        data = {
            "model": "grok-imagine-image-edit",
            "prompt": "Transform this pixel art character into a realistic human cosplay photo. Requirements: realistic photography style, maintain character's outfit and colors, professional cosplay quality, natural lighting",
            "n": 1,
            "size": "1024x1024",
            "response_format": "url"
        }
        
        print("\n[2] 发送请求...")
        response = requests.post(
            f"{API_BASE}/v1/images/edits",
            headers={"Authorization": f"Bearer {API_KEY}"},
            files=files,
            data=data,
            timeout=120
        )
    
    print(f"\n[3] 响应状态: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print("   ✅ 图片编辑成功！")
        
        if "data" in result:
            for idx, img in enumerate(result["data"]):
                url = img.get("url", "")
                print(f"\n   图片 {idx + 1}: {url}")
        
        # 保存结果
        output_file = "image_edit_direct_result.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"\n   完整响应已保存到: {output_file}")
        
    else:
        print(f"   ❌ 请求失败")
        print(f"   错误信息: {response.text}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("用法: python test_image_edit.py <像素图路径>")
        print("示例: python test_image_edit.py pixel_character.png")
        sys.exit(1)
    
    pixel_image = sys.argv[1]
    
    # 测试两种方法
    test_image_edit_with_roleplay(pixel_image)
    print("\n" + "=" * 60 + "\n")
    test_image_edit_direct_api(pixel_image)
