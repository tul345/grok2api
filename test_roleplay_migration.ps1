# 角色扮演功能测试脚本

Write-Host "=== 角色扮演功能迁移验证 ===" -ForegroundColor Cyan
Write-Host ""

# 检查后端文件
Write-Host "1. 检查后端文件..." -ForegroundColor Yellow
$backendFiles = @(
    "D:\grok2api\app\products\web\webui\roleplay.py",
    "D:\grok2api\app\products\web\webui\roleplay_injection.py"
)

foreach ($file in $backendFiles) {
    if (Test-Path $file) {
        Write-Host "   $(Split-Path $file -Leaf)" -ForegroundColor Green
    } else {
        Write-Host "   $(Split-Path $file -Leaf) 缺失" -ForegroundColor Red
    }
}

# 检查前端文件
Write-Host ""
Write-Host "2. 检查前端文件..." -ForegroundColor Yellow
$frontendFiles = @(
    "D:\grok2api\app\statics\js\webui\roleplay.js",
    "D:\grok2api\app\statics\webui\roleplay.html"
)

foreach ($file in $frontendFiles) {
    if (Test-Path $file) {
        Write-Host "   $(Split-Path $file -Leaf)" -ForegroundColor Green
    } else {
        Write-Host "   $(Split-Path $file -Leaf) 缺失" -ForegroundColor Red
    }
}

# 检查路由注册
Write-Host ""
Write-Host "3. 检查路由注册..." -ForegroundColor Yellow
$initContent = Get-Content "D:\grok2api\app\products\web\webui\__init__.py" -Raw
if ($initContent -match "roleplay_router") {
    Write-Host "   roleplay_router 已注册" -ForegroundColor Green
} else {
    Write-Host "   roleplay_router 未注册" -ForegroundColor Red
}

# 检查chat.py集成
Write-Host ""
Write-Host "4. 检查chat.py集成..." -ForegroundColor Yellow
$chatContent = Get-Content "D:\grok2api\app\products\web\webui\chat.py" -Raw
if ($chatContent -match "inject_roleplay_prompt") {
    Write-Host "   inject_roleplay_prompt 已导入" -ForegroundColor Green
} else {
    Write-Host "   inject_roleplay_prompt 未导入" -ForegroundColor Red
}

# 检查pages.py
Write-Host ""
Write-Host "5. 检查pages.py..." -ForegroundColor Yellow
$pagesContent = Get-Content "D:\grok2api\app\products\web\webui\pages.py" -Raw
if ($pagesContent -match "webui_roleplay_page") {
    Write-Host "   roleplay页面路由已添加" -ForegroundColor Green
} else {
    Write-Host "   roleplay页面路由未添加" -ForegroundColor Red
}

# 检查文档
Write-Host ""
Write-Host "6. 检查文档文件..." -ForegroundColor Yellow
$docFiles = @(
    "D:\grok2api\docs\角色扮演功能说明.md",
    "D:\grok2api\docs\角色卡模板_基础.json"
)

foreach ($file in $docFiles) {
    if (Test-Path $file) {
        Write-Host "   $(Split-Path $file -Leaf)" -ForegroundColor Green
    } else {
        Write-Host "   $(Split-Path $file -Leaf) 缺失" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "=== 验证完成 ===" -ForegroundColor Cyan
Write-Host ""
Write-Host "下一步操作：" -ForegroundColor Yellow
Write-Host "1. 重启服务：cd D:\grok2api && python -m app.main"
Write-Host "2. 访问角色扮演页面：http://localhost:8000/webui/roleplay"
Write-Host "3. 创建角色卡并测试功能"
Write-Host ""
