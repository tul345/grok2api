import json
from pathlib import Path
from app.platform.paths import data_path

print("=== 创建测试角色卡 ===")
print()

# 创建测试角色卡
test_character = {
    "id": "test_character_001",
    "name": "测试助手",
    "description": "这是一个用于测试角色扮演功能的测试角色。",
    "personality": "友好、专业、乐于助人",
    "scenario": "你是一个AI助手，正在帮助用户测试角色扮演功能。",
    "first_mes": "你好！我是测试助手，很高兴为你服务。",
    "mes_example": "用户：你好\n测试助手：你好！有什么我可以帮助你的吗？",
    "system_prompt": "请保持友好和专业的态度。",
    "world_info": [
        {
            "key": "测试信息",
            "content": "这是一条测试用的世界书信息。",
            "enabled": True,
            "keywords": "测试,test"
        }
    ],
    "enabled": True,
    "created_at": 1713700000,
    "updated_at": 1713700000
}

# 保存角色卡
characters_dir = data_path("characters")
characters_dir.mkdir(parents=True, exist_ok=True)

character_file = characters_dir / (test_character["id"] + ".json")
with open(character_file, "w", encoding="utf-8") as f:
    json.dump(test_character, f, ensure_ascii=False, indent=2)

print(f" 测试角色卡已创建: {character_file}")
print(f"  角色名称: {test_character['name']}")
print(f"  角色ID: {test_character['id']}")
print()

# 创建测试配置（禁用状态）
config = {
    "enabled": False,
    "active_character_id": "",
    "injection_position": "start",
    "priority_level": "high",
    "include_world_info": True,
    "include_example_dialogue": True,
    "deep_immersion_mode": False,
    "post_history_reinforcement": True
}

config_file = data_path("roleplay_config.json")
with open(config_file, "w", encoding="utf-8") as f:
    json.dump(config, f, ensure_ascii=False, indent=2)

print(f" 测试配置已创建: {config_file}")
print("  状态: 禁用（需要手动启用）")
print()

print("=== 测试数据创建完成 ===")
