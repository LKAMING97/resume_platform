// CDN回退方案 - 确保应用在CDN加载失败时仍能正常运行

// 检查Bootstrap是否成功加载
function checkBootstrap() {
    if (typeof bootstrap === 'undefined') {
        console.error('⚠️ Bootstrap未成功加载，应用基本功能可能受限');
        loadBasicFallbackStyles();
        showNotification('警告：CDN资源加载失败，应用可能无法正常显示某些功能');
    } else {
        console.log('✅ Bootstrap加载成功');
    }
}

// 加载基本的回退样式
function loadBasicFallbackStyles() {
    const style = document.createElement('style');
    style.textContent = `
        /* 基本布局回退样式 */
        body {
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 0;
            background-color: #f8f9fa;
        }
        
        /* 导航栏基本样式 */
        .navbar {
            background-color: #007bff;
            color: white;
            padding: 10px 20px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        
        .navbar a {
            color: white;
            text-decoration: none;
            margin: 0 10px;
        }
        
        /* 容器样式 */
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        
        /* 按钮基本样式 */
        button {
            background-color: #007bff;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            cursor: pointer;
        }
        
        button:hover {
            background-color: #0056b3;
        }
        
        /* 表格基本样式 */
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }
        
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        
        th {
            background-color: #f2f2f2;
        }
        
        /* 卡片基本样式 */
        .card {
            border: 1px solid #ddd;
            border-radius: 4px;
            padding: 16px;
            margin: 16px 0;
            background-color: white;
        }
    `;
    document.head.appendChild(style);
}

// 显示通知
function showNotification(message) {
    const notification = document.createElement('div');
    notification.className = 'fallback-notification';
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background-color: #ffc107;
        color: #212529;
        padding: 12px 20px;
        border-radius: 4px;
        z-index: 9999;
        box-shadow: 0 2px 10px rgba(0,0,0,0.2);
    `;
    
    document.body.appendChild(notification);
    
    // 5秒后移除通知
    setTimeout(() => {
        notification.style.opacity = '0';
        notification.style.transition = 'opacity 0.5s';
        setTimeout(() => {
            if (document.body.contains(notification)) {
                document.body.removeChild(notification);
            }
        }, 500);
    }, 5000);
}

// 为按钮添加简单的点击效果（如果Bootstrap未加载）
function enhanceButtonInteractions() {
    const buttons = document.querySelectorAll('button');
    buttons.forEach(button => {
        button.addEventListener('mousedown', () => {
            button.style.transform = 'translateY(1px)';
        });
        
        button.addEventListener('mouseup', () => {
            button.style.transform = 'translateY(0)';
        });
    });
}

// 确保DOM加载完成后执行
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        checkBootstrap();
        enhanceButtonInteractions();
    });
} else {
    checkBootstrap();
    enhanceButtonInteractions();
}