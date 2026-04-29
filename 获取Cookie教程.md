# 手动获取 Cloudflare Cookie 教程

## 步骤 1：打开浏览器开发者工具

1. 打开 Chrome/Edge 浏览器
2. 按 F12 打开开发者工具
3. 切换到 **Network（网络）** 标签

## 步骤 2：访问 Grok 并完成验证

1. 访问 https://grok.com
2. 如果出现 Cloudflare 验证页面，完成验证
3. 登录你的 Grok 账号

## 步骤 3：复制 Cookie

1. 在 Network 标签中，找到任意一个请求（比如 `grok.com` 或其他请求）
2. 点击该请求
3. 在右侧面板找到 **Request Headers（请求头）**
4. 找到 `Cookie:` 这一行
5. **复制完整的 Cookie 值**（从第一个字符到最后，可能很长）

示例：
```
Cookie: sso=eyJ0eXAiOiJKV1QiLCJhbGc...; cf_clearance=abc123...; x-userid=...; 其他cookie
```

## 步骤 4：复制 User-Agent

1. 在同一个请求的 Request Headers 中
2. 找到 `User-Agent:` 这一行
3. 复制完整的 User-Agent 值

示例：
```
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36
```

## 步骤 5：更新配置文件

编辑 `data/config.toml`，找到 `[proxy.clearance]` 部分：

```toml
[proxy.clearance]
# 改为 manual 模式
mode = "manual"

# 粘贴你复制的完整 Cookie
cf_cookies = "sso=eyJ0eXAiOiJKV1QiLCJhbGc...; cf_clearance=abc123...; x-userid=..."

# 粘贴你复制的 User-Agent
user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36..."

# 根据你的浏览器选择（Chrome 用户保持默认）
browser = "chrome136"
```

## 步骤 6：重启服务

```bash
# 停止当前服务（Ctrl+C）
# 重新启动
python app/main.py
```

## 步骤 7：测试上传

1. 打开 http://localhost:9000/webui/chat
2. 拖拽一张图片到聊天框
3. 查看是否成功上传

## 注意事项

- Cookie 会过期（通常几小时到几天），过期后需要重新获取
- 确保复制的是**完整的** Cookie 字符串，不要遗漏
- User-Agent 必须与获取 Cookie 时使用的浏览器匹配
- 如果仍然失败，可能是 Cookie 已过期，重新获取即可

## 故障排除

### 问题：仍然 403 错误
- 检查 Cookie 是否完整复制
- 检查 Cookie 是否已过期（重新获取）
- 确认 User-Agent 正确

### 问题：找不到 Cookie
- 确保已经登录 Grok
- 刷新页面后再查看 Network 标签
- 选择 `grok.com` 域名下的请求

### 问题：Cookie 太长无法复制
- 右键点击 Cookie 值 → 复制值
- 或者在 Console 标签输入：`document.cookie` 并复制结果
