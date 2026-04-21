# 拖拽上传功能验证脚本
# 用法: .\verify_drag_drop.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  拖拽上传功能验证脚本" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$allPassed = $true

# 检查 JavaScript 文件
Write-Host "[1/4] 检查 JavaScript 文件..." -ForegroundColor Yellow
$jsFile = "app/statics/js/webui/chat.js"
if (Test-Path $jsFile) {
    $jsContent = Get-Content $jsFile -Raw
    if ($jsContent -match "Drag and drop file upload support") {
        Write-Host "  ✓ JavaScript 代码已添加" -ForegroundColor Green
    } else {
        Write-Host "  ✗ JavaScript 代码未找到" -ForegroundColor Red
        $allPassed = $false
    }
    
    if ($jsContent -match "dropZone\.addEventListener\('drop'") {
        Write-Host "  ✓ Drop 事件监听器已添加" -ForegroundColor Green
    } else {
        Write-Host "  ✗ Drop 事件监听器未找到" -ForegroundColor Red
        $allPassed = $false
    }
} else {
    Write-Host "  ✗ 文件不存在: $jsFile" -ForegroundColor Red
    $allPassed = $false
}
Write-Host ""

# 检查 CSS 文件
Write-Host "[2/4] 检查 CSS 文件..." -ForegroundColor Yellow
$cssFile = "app/statics/css/app.css"
if (Test-Path $cssFile) {
    $cssContent = Get-Content $cssFile -Raw
    if ($cssContent -match "\.webui-workspace\.drag-over") {
        Write-Host "  ✓ CSS 样式已添加" -ForegroundColor Green
    } else {
        Write-Host "  ✗ CSS 样式未找到" -ForegroundColor Red
        $allPassed = $false
    }
    
    if ($cssContent -match "@keyframes dragPulse") {
        Write-Host "  ✓ 动画样式已添加" -ForegroundColor Green
    } else {
        Write-Host "  ✗ 动画样式未找到" -ForegroundColor Red
        $allPassed = $false
    }
} else {
    Write-Host "  ✗ 文件不存在: $cssFile" -ForegroundColor Red
    $allPassed = $false
}
Write-Host ""

# 检查中文国际化
Write-Host "[3/4] 检查中文国际化..." -ForegroundColor Yellow
$zhFile = "app/statics/i18n/zh.json"
if (Test-Path $zhFile) {
    $zhContent = Get-Content $zhFile -Raw
    if ($zhContent -match '"filesAdded"') {
        Write-Host "  ✓ 中文文本已添加" -ForegroundColor Green
    } else {
        Write-Host "  ✗ 中文文本未找到" -ForegroundColor Red
        $allPassed = $false
    }
} else {
    Write-Host "  ✗ 文件不存在: $zhFile" -ForegroundColor Red
    $allPassed = $false
}
Write-Host ""

# 检查英文国际化
Write-Host "[4/4] 检查英文国际化..." -ForegroundColor Yellow
$enFile = "app/statics/i18n/en.json"
if (Test-Path $enFile) {
    $enContent = Get-Content $enFile -Raw
    if ($enContent -match '"filesAdded"') {
        Write-Host "  ✓ 英文文本已添加" -ForegroundColor Green
    } else {
        Write-Host "  ✗ 英文文本未找到" -ForegroundColor Red
        $allPassed = $false
    }
} else {
    Write-Host "  ✗ 文件不存在: $enFile" -ForegroundColor Red
    $allPassed = $false
}
Write-Host ""

# 总结
Write-Host "========================================" -ForegroundColor Cyan
if ($allPassed) {
    Write-Host "  ✓ 所有检查通过！" -ForegroundColor Green
    Write-Host ""
    Write-Host "下一步操作：" -ForegroundColor Yellow
    Write-Host "  1. 重启服务器" -ForegroundColor White
    Write-Host "  2. 清除浏览器缓存或硬刷新 (Ctrl + F5)" -ForegroundColor White
    Write-Host "  3. 打开 WebChat 页面测试拖拽功能" -ForegroundColor White
} else {
    Write-Host "  ✗ 部分检查失败" -ForegroundColor Red
    Write-Host ""
    Write-Host "请检查上述失败项并重新运行此脚本" -ForegroundColor Yellow
}
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 显示文件统计
Write-Host "文件统计：" -ForegroundColor Cyan
if (Test-Path $jsFile) {
    $jsLines = (Get-Content $jsFile).Count
    Write-Host "  chat.js: $jsLines 行" -ForegroundColor White
}
if (Test-Path $cssFile) {
    $cssLines = (Get-Content $cssFile).Count
    Write-Host "  app.css: $cssLines 行" -ForegroundColor White
}
Write-Host ""
