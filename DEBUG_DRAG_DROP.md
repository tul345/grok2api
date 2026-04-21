# 拖拽上传功能调试指南

## 问题排查步骤

### 1. 清除浏览器缓存
由于 HTML 中使用了版本号参数（`?v={{APP_VERSION}}`），浏览器可能缓存了旧版本的 JS 和 CSS 文件。

**解决方法：**
- **Chrome/Edge**: 按 `Ctrl + Shift + Delete`，选择"缓存的图片和文件"，清除缓存
- **Firefox**: 按 `Ctrl + Shift + Delete`，选择"缓存"，清除缓存
- **或者使用硬刷新**: 按 `Ctrl + F5` 或 `Ctrl + Shift + R`

### 2. 检查文件是否正确加载

打开浏览器开发者工具（按 `F12`），然后：

#### 检查 JavaScript
1. 切换到 **Console** 标签
2. 输入以下代码并回车：
```javascript
document.querySelector('.webui-workspace')
```
3. 应该返回一个 DOM 元素，而不是 `null`

#### 检查事件监听器
1. 切换到 **Elements** 标签
2. 找到 class 为 `webui-workspace` 的元素
3. 在右侧面板切换到 **Event Listeners** 标签
4. 展开 `drop`、`dragenter`、`dragover`、`dragleave`
5. 应该能看到对应的事件监听器

#### 检查 CSS
1. 切换到 **Elements** 标签
2. 选中 class 为 `webui-workspace` 的元素
3. 在右侧 **Styles** 面板中搜索 `drag-over`
4. 应该能看到 `.webui-workspace.drag-over::before` 和 `::after` 样式

### 3. 手动测试拖拽功能

在浏览器控制台（Console）中运行以下代码来测试：

```javascript
// 测试 1: 检查 dropZone 是否存在
const dropZone = document.querySelector('.webui-workspace');
console.log('Drop zone found:', dropZone !== null);

// 测试 2: 手动添加 drag-over 类
if (dropZone) {
  dropZone.classList.add('drag-over');
  console.log('Added drag-over class. You should see visual feedback now.');
  
  // 3秒后移除
  setTimeout(() => {
    dropZone.classList.remove('drag-over');
    console.log('Removed drag-over class.');
  }, 3000);
}

// 测试 3: 检查事件监听器
console.log('Event listeners:', getEventListeners(dropZone));
```

### 4. 检查服务器是否重启

确保你已经重启了 Grok2API 服务器：

```bash
# 停止服务器（如果正在运行）
# 然后重新启动
python main.py
# 或者你使用的启动命令
```

### 5. 检查 HTML 文件

确认 `app/statics/webui/chat.html` 中包含正确的 CSS 和 JS 引用：

```html
<link href="/static/css/app.css?v={{APP_VERSION}}" rel="stylesheet">
<script src="/static/js/webui/chat.js?v={{APP_VERSION}}"></script>
```

### 6. 查看网络请求

1. 打开开发者工具的 **Network** 标签
2. 刷新页面
3. 查找 `app.css` 和 `chat.js` 文件
4. 点击文件名，查看 **Response** 标签
5. 确认文件内容包含新添加的代码

**检查 app.css:**
搜索 `drag-over` 应该能找到相关样式

**检查 chat.js:**
搜索 `Drag and drop file upload support` 应该能找到相关代码

### 7. 常见问题

#### 问题 1: 拖拽时没有视觉反馈
**原因**: CSS 样式未加载或被覆盖
**解决**: 
- 清除缓存并硬刷新
- 检查 CSS 文件是否正确加载
- 检查是否有其他 CSS 规则覆盖了样式

#### 问题 2: 拖拽后文件没有添加
**原因**: JavaScript 代码未执行或有错误
**解决**:
- 打开 Console 查看是否有 JavaScript 错误
- 确认 `preparePendingFiles` 函数存在
- 检查 `pendingFiles` 变量是否可访问

#### 问题 3: 拖拽到某些区域无效
**原因**: 事件被其他元素拦截
**解决**:
- 确保拖拽到 `.webui-workspace` 区域内
- 避免拖拽到侧边栏或其他覆盖元素上

### 8. 验证代码完整性

运行以下命令检查文件是否包含新代码：

**Windows PowerShell:**
```powershell
# 检查 JavaScript
Select-String -Path "app/statics/js/webui/chat.js" -Pattern "Drag and drop"

# 检查 CSS
Select-String -Path "app/statics/css/app.css" -Pattern "drag-over"

# 检查国际化
Select-String -Path "app/statics/i18n/zh.json" -Pattern "filesAdded"
```

**Linux/Mac:**
```bash
# 检查 JavaScript
grep -n "Drag and drop" app/statics/js/webui/chat.js

# 检查 CSS
grep -n "drag-over" app/statics/css/app.css

# 检查国际化
grep -n "filesAdded" app/statics/i18n/zh.json
```

### 9. 最终测试步骤

1. ✅ 重启服务器
2. ✅ 清除浏览器缓存
3. ✅ 硬刷新页面（Ctrl + F5）
4. ✅ 打开开发者工具检查是否有错误
5. ✅ 拖拽一个图片文件到聊天区域
6. ✅ 应该看到虚线边框和提示文字
7. ✅ 松开鼠标后应该看到成功提示
8. ✅ 文件应该出现在输入框上方

## 如果仍然无法工作

请提供以下信息：

1. 浏览器类型和版本
2. 控制台中的错误信息（如果有）
3. Network 标签中 `chat.js` 和 `app.css` 的加载状态
4. 运行上述测试代码的输出结果

## 快速验证脚本

将以下代码粘贴到浏览器控制台，一键检查所有关键点：

```javascript
(function() {
  console.log('=== 拖拽功能诊断 ===');
  
  // 1. 检查 dropZone
  const dropZone = document.querySelector('.webui-workspace');
  console.log('✓ Drop zone exists:', dropZone !== null);
  
  // 2. 检查 CSS
  const styles = window.getComputedStyle(document.documentElement);
  console.log('✓ CSS loaded:', styles.getPropertyValue('--bg') !== '');
  
  // 3. 检查函数
  console.log('✓ preparePendingFiles exists:', typeof preparePendingFiles !== 'undefined');
  
  // 4. 测试视觉效果
  if (dropZone) {
    console.log('Testing visual feedback...');
    dropZone.classList.add('drag-over');
    setTimeout(() => {
      dropZone.classList.remove('drag-over');
      console.log('✓ Visual feedback test complete');
    }, 2000);
  }
  
  console.log('=== 诊断完成 ===');
})();
```
