document.addEventListener('DOMContentLoaded', function() {
    // DOM元素
    const textInput = document.getElementById('text-input');
    const sendTextBtn = document.getElementById('send-text');
    const voiceInputBtn = document.getElementById('voice-input');
    const outputContainer = document.getElementById('output-container');
    const audioContainer = document.getElementById('audio-container');
    const audioPlayer = document.getElementById('audio-player');
    const themeToggle = document.getElementById('theme-toggle');
    const searchBar = document.getElementById('search-bar');
    const featureNavItems = document.querySelectorAll('.feature-nav-item');

    // 收藏功能相关元素
    const favoriteContainer = document.getElementById('favorite-container');
    const favoriteBtn = document.getElementById('favorite-btn');
    const queryFavoritesBtn = document.getElementById('query-favorites');
    const favoriteRegionSelect = document.getElementById('favorite-region');
    const runServerBtn = document.getElementById('run-server');
    const serverStatus = document.getElementById('server-status');


    // 车位追踪相关变量
    let parkingSubscriptionId = null;
    const STATUS_CHECK_INTERVAL = 35000; // 略大于后端设置的30秒
    let statusCheckTimer = null;

    // 收藏功能相关变量
    //const FAVORITE_API_ENDPOINT = 'http://localhost:8003'; // 假设后端API运行在8003端口
    const FAVORITE_API_ENDPOINT = 'http://172.20.10.4:8003'; // 假设后端API运行在8003端口
    const USER_ID = 'web-user-123'; // 固定用户ID，实际应用中应该是动态的
    let favoriteRegions = []; // 存储用户收藏的区域

    // 服务器状态相关变量
    let serverRunning = false;
    let serverCommandId = null;


    // 地理位置相关变量
    let userLocation = null; // 存储用户地理位置
    let locationObtained = false; // 标记是否已获取地理位置

    /**
     * 获取用户当前地理位置
     * 使用HTML5 Geolocation API
     */
    function getUserLocation() {
        if (!navigator.geolocation) {
            console.warn('您的浏览器不支持地理位置功能');
            outputContainer.innerHTML = '<p class="text-yellow-500">您的浏览器不支持地理位置功能，无法获取附近停车位</p>';
            return;
        }

        // 显示获取中提示
        outputContainer.innerHTML = '<p class="text-blue-500">正在获取您的地理位置，请稍候...</p>';

        navigator.geolocation.getCurrentPosition(
            (position) => {
                const { latitude, longitude } = position.coords;
                // 这里我们使用经纬度作为地理位置标识
                // 在实际应用中，您可能需要调用逆地理编码API将经纬度转换为具体地址
                userLocation = `纬度:${latitude.toFixed(6)},经度:${longitude.toFixed(6)}`;
                locationObtained = true;
                console.log('成功获取地理位置:', userLocation);
                outputContainer.innerHTML = '<p class="text-green-500">地理位置获取成功</p>';
            },
            (error) => {
                console.error('获取地理位置失败:', error.message);
                locationObtained = false; // 确保标记为未获取
                switch (error.code) {
                    case error.PERMISSION_DENIED:
                        outputContainer.innerHTML = '<p class="text-red-500">您拒绝了地理位置请求，无法获取附近停车位</p>';
                        break;
                    case error.POSITION_UNAVAILABLE:
                        outputContainer.innerHTML = '<p class="text-red-500">地理位置信息不可用，请检查设备设置</p>';
                        break;
                    case error.TIMEOUT:
                        outputContainer.innerHTML = '<p class="text-red-500">获取地理位置超时，请稍后重试</p>';
                        break;
                    default:
                        outputContainer.innerHTML = '<p class="text-red-500">获取地理位置时发生未知错误: ' + error.message + '</p>';
                }
            },
            {
                enableHighAccuracy: false, // 降低精度要求以提高获取速度
                timeout: 15000, // 增加超时时间到15秒
                maximumAge: 0
            }
        );
    }

    // 页面加载完成后初始化
    window.addEventListener('load', function() {
        getUserLocation();
        initFavoriteFeature();
    });

    // 【重要】请在这里配置您的Dify工作流API端点和API密钥
// Dify API端点示例: 'https://api.dify.ai/v1/workflows/f11a096c-1312-4f5e-9232-921a5b8d9726/runs'
const DIFY_API_ENDPOINT = 'https://workshop-dify.psynclabs.com/v1/workflows/run'; 
const DIFY_API_KEY = ''; // Do not expose private API keys in browser code.

/**
 * 登出功能
 * 清除本地存储中的登录状态并跳转到登录页面
 */
function logout() {
    localStorage.removeItem('isLoggedIn');
    window.location.href = 'login.html';
}

// 页面加载完成后添加登出按钮事件监听器
window.addEventListener('load', function() {
    // 检查是否存在登出按钮，如果不存在则创建
    let logoutBtn = document.getElementById('logout-btn');
    if (!logoutBtn) {
        // 创建登出按钮
        logoutBtn = document.createElement('button');
        logoutBtn.id = 'logout-btn';
        logoutBtn.className = 'liquid-glass-button text-white py-2 px-4 rounded-lg font-medium ml-4';
        logoutBtn.innerHTML = '<i class="fas fa-sign-out-alt mr-1"></i> 登出';
        logoutBtn.addEventListener('click', logout);

        // 将按钮添加到导航栏
        const navElement = document.querySelector('nav');
        if (navElement) {
            navElement.appendChild(logoutBtn);
        }
    } else {
        // 如果按钮已存在，添加事件监听器
        logoutBtn.addEventListener('click', logout);
    }
});

    // 可用的停车位区域（与后端CAMERA_MAPPING对应）
    const AVAILABLE_REGIONS = [
        { id: 'A', name: '区域A' },
        { id: 'B', name: '区域B' },
        { id: '服装界路南侧临时停车点', name: '服装界路南侧临时停车点' },
        { id: '公司北侧', name: '公司北侧' },
        { id: '公司南侧', name: '公司南侧' },
        { id: '公司西侧', name: '公司西侧' }
    ];

    // 检查系统主题偏好
    const isDarkModePreferred = window.matchMedia('(prefers-color-scheme: dark)').matches;
    if (isDarkModePreferred) {
        document.documentElement.classList.add('dark');
    }

    // 主题切换
    themeToggle.addEventListener('click', function() {
        // 切换主题类
        if (document.body.classList.contains('theme-dark')) {
            document.body.classList.remove('theme-dark');
            document.body.classList.add('theme-light');
            // 更新图标为月亮
            this.innerHTML = '<i class="fas fa-moon"></i>';
        } else {
            document.body.classList.remove('theme-light');
            document.body.classList.add('theme-dark');
            // 更新图标为太阳
            this.innerHTML = '<i class="fas fa-sun"></i>';
        }
    });
    
    // 初始化主题
    if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
        document.body.classList.add('theme-dark');
        if (themeToggle) {
            themeToggle.innerHTML = '<i class="fas fa-sun"></i>';
        }
    } else {
        document.body.classList.add('theme-light');
        if (themeToggle) {
            themeToggle.innerHTML = '<i class="fas fa-moon"></i>';
        }
    }

    // 搜索栏功能
    if (searchBar) {
        searchBar.addEventListener('input', function() {
            const searchTerm = this.value.toLowerCase();
            const sections = document.querySelectorAll('section[id]');
            
            sections.forEach(section => {
                const sectionTitle = section.querySelector('h2');
                if (sectionTitle) {
                    const titleText = sectionTitle.textContent.toLowerCase();
                    if (titleText.includes(searchTerm)) {
                        section.style.display = 'block';
                        // 滚动到匹配的区域
                        section.scrollIntoView({ behavior: 'smooth', block: 'start' });
                    } else {
                        section.style.display = 'none';
                    }
                }
            });
        });
    }

    // 功能选择栏交互
    if (featureNavItems.length > 0) {
        featureNavItems.forEach(item => {
            item.addEventListener('click', function(e) {
                e.preventDefault();
                
                // 移除所有活动状态
                featureNavItems.forEach(navItem => {
                    navItem.classList.remove('active');
                });
                
                // 添加当前活动状态
                this.classList.add('active');
                
                // 获取目标区域ID
                const targetId = this.getAttribute('href');
                if (targetId) {
                    const targetSection = document.querySelector(targetId);
                    if (targetSection) {
                        // 滚动到目标区域
                        targetSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
                    }
                }
            });
        });
    }

    // 运行服务器按钮点击事件
    if (runServerBtn) {
        runServerBtn.addEventListener('click', function() {
            if (serverRunning) {
                stopServer();
            } else {
                startServer();
            }
        });
    }

    // 启动服务器
    function startServer() {
        if (serverRunning) return;

        // 更新UI
        if (serverStatus) {
            serverStatus.textContent = '服务器启动中...';
            serverStatus.className = 'text-yellow-500';
        }

        // 这里应该调用后端API来启动服务器
        // 由于没有实际的API，我们模拟一个延迟响应
        setTimeout(() => {
            serverRunning = true;
            if (serverStatus) {
                serverStatus.textContent = '服务器已启动';
                serverStatus.className = 'text-green-500';
            }
            if (runServerBtn) {
                runServerBtn.textContent = '停止服务器';
            }
            outputContainer.innerHTML = '<p class="text-green-500">服务器已成功启动</p>';
        }, 1500);
    }

    // 停止服务器
    function stopServer() {
        if (!serverRunning) return;

        // 更新UI
        if (serverStatus) {
            serverStatus.textContent = '服务器停止中...';
            serverStatus.className = 'text-yellow-500';
        }

        // 这里应该调用后端API来停止服务器
        // 由于没有实际的API，我们模拟一个延迟响应
        setTimeout(() => {
            serverRunning = false;
            if (serverStatus) {
                serverStatus.textContent = '服务器已停止';
                serverStatus.className = 'text-red-500';
            }
            if (runServerBtn) {
                runServerBtn.textContent = '启动服务器';
            }
            outputContainer.innerHTML = '<p class="text-red-500">服务器已成功停止</p>';
        }, 1000);
    }

    // 初始化收藏功能
    function initFavoriteFeature() {
        // 填充区域选择下拉框
        if (favoriteRegionSelect) {
            AVAILABLE_REGIONS.forEach(region => {
                const option = document.createElement('option');
                option.value = region.id;
                option.textContent = region.name;
                favoriteRegionSelect.appendChild(option);
            });
        }

        // 加载用户收藏
        loadUserFavorites();

        // 收藏按钮点击事件
        if (favoriteBtn) {
            favoriteBtn.addEventListener('click', function() {
                if (!favoriteRegionSelect) return;
                const regionId = favoriteRegionSelect.value;
                addFavoriteRegion(regionId);
            });
        }

        // 一键查询收藏按钮点击事件
        if (queryFavoritesBtn) {
            queryFavoritesBtn.addEventListener('click', function() {
                queryFavoriteRegions();
            });
        }
    }

    // 加载用户收藏的区域
    function loadUserFavorites() {
        fetch(`${FAVORITE_API_ENDPOINT}/favorites/${USER_ID}`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json'
            }
        })
        .then(response => {
            if (!response.ok) {
                throw new Error('加载收藏失败: ' + response.statusText);
            }
            return response.json();
        })
        .then(result => {
            favoriteRegions = result.favorites || [];
            updateFavoriteUI();
            console.log('成功加载用户收藏:', favoriteRegions);
        })
        .catch(error => {
            console.error('加载用户收藏失败:', error);
            showError('加载收藏失败: ' + error.message);
        });
    }

    // 添加收藏区域
    function addFavoriteRegion(regionId) {
        // 检查是否选择了区域
        if (!regionId || regionId === '') {
            showError('请先选择一个要收藏的区域');
            return;
        }
        
        // 检查是否已经收藏了该区域
        const isAlreadyFavorite = favoriteRegions.some(fav => fav.region_id === regionId);
        if (isAlreadyFavorite) {
            showError('该区域已经被收藏');
            return;
        }

        // 检查是否已达到收藏上限
        if (favoriteRegions.length >= 3) {
            showError('每个用户最多只能收藏3个停车位区域');
            return;
        }

        // 获取区域名称
        const region = AVAILABLE_REGIONS.find(r => r.id === regionId);
        const regionName = region ? region.name : regionId;

        fetch(`${FAVORITE_API_ENDPOINT}/favorites/${USER_ID}/${regionId}?name=${encodeURIComponent(regionName)}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        })
        .then(response => {
            if (!response.ok) {
                return response.json().then(errorData => {
                    throw new Error('添加收藏失败: ' + (errorData.detail || response.statusText));
                });
            }
            return response.json();
        })
        .then(result => {
            console.log('添加收藏成功:', result);
            outputContainer.innerHTML = `<p class="text-green-500">成功收藏区域 ${regionName}</p>`;
            loadUserFavorites(); // 重新加载收藏列表
        })
        .catch(error => {
            console.error('添加收藏失败:', error);
            showError('添加收藏失败: ' + error.message);
        });
    }

    // 删除收藏区域
    function deleteFavoriteRegion(regionId) {
        fetch(`${FAVORITE_API_ENDPOINT}/favorites/${USER_ID}/${regionId}`, {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json'
            }
        })
        .then(response => {
            if (!response.ok) {
                return response.json().then(errorData => {
                    throw new Error('取消收藏失败: ' + (errorData.detail || response.statusText));
                });
            }
            return response.json();
        })
        .then(result => {
            console.log('取消收藏成功:', result);
            outputContainer.innerHTML = `<p class="text-green-500">成功取消收藏区域 ${result.deleted.name}</p>`;
            loadUserFavorites(); // 重新加载收藏列表
        })
        .catch(error => {
            console.error('取消收藏失败:', error);
            showError('取消收藏失败: ' + error.message);
        });
    }

    // 一键查询收藏区域状态
    function queryFavoriteRegions() {
        if (favoriteRegions.length === 0) {
            showError('您还没有收藏任何停车位区域');
            return;
        }

        // 显示加载状态
        outputContainer.innerHTML = '<div class="loading-spinner"></div><p class="text-center text-gray-500">查询中...</p>';
        audioContainer.classList.add('hidden');

        // 向后端API发送请求进行查询
        fetch(`${FAVORITE_API_ENDPOINT}/favorites/${USER_ID}/query`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json'
            }
        })
        .then(response => {
            if (!response.ok) {
                return response.json().then(errorData => {
                    throw new Error('查询失败: ' + (errorData.detail || response.statusText));
                });
            }
            return response.json();
        })
        .then(result => {
            // 获取查询结果文本
            const responseText = result.response_text || '';
            const audioUrl = result.audio_url;

            // 更新UI显示查询结果
            outputContainer.innerHTML = `<p>${responseText}</p>`;

            // 填充到textarea中供用户查看
            textInput.value = responseText;

            // 使用浏览器内置的语音合成朗读内容
            const utterance = new SpeechSynthesisUtterance(responseText);
            utterance.lang = 'zh-CN';
            speechSynthesis.speak(utterance);

            // 解析文本结果，提取每个区域的空位状态信息
            parseParkingStatus(responseText);
            
            console.log('成功解析并更新了收藏区域状态');
        })
        .catch(error => {
            console.error('查询收藏区域状态失败:', error);
            showError('查询失败: ' + error.message);
        });
    }

    // 解析停车状态文本，提取每个区域的空位信息
    function parseParkingStatus(text) {
        // 清除之前的状态信息
        favoriteRegions.forEach(region => {
            delete region.available_spots;
            delete region.total_spots;
        });

        // 匹配格式："区域名称当前空闲车位数是x比y" 的文本，增强匹配模式以处理更多格式
        const pattern = /([^，。,;]+当前空闲车位数是(\d+)比(\d+))/g;
        let match;

        while ((match = pattern.exec(text)) !== null) {
            const fullMatch = match[0];
            let rawRegionName = match[1].replace('当前空闲车位数是' + match[2] + '比' + match[3], '');
            // 去除可能的空格和换行符
            rawRegionName = rawRegionName.trim();
            const available = parseInt(match[2]);
            const total = parseInt(match[3]);

            // 转换区域名称以匹配收藏列表中的名称
            let normalizedRegionName = rawRegionName;
            if (rawRegionName.includes('A停车场')) {
                normalizedRegionName = '区域A';
            } else if (rawRegionName.includes('B停车场')) {
                normalizedRegionName = '区域B';
            } else if (rawRegionName.includes('服装界路南侧临时停车点')) {
                normalizedRegionName = '服装界路南侧临时停车点';
            } else if (rawRegionName.includes('公司北侧')) {
                normalizedRegionName = '公司北侧';
            } else if (rawRegionName.includes('公司南侧')) {
                normalizedRegionName = '公司南侧';
            } else if (rawRegionName.includes('公司西侧')) {
                normalizedRegionName = '公司西侧';
            }

            // 查找对应的收藏区域
            const region = favoriteRegions.find(fav => 
                fav.name.includes(normalizedRegionName) || 
                normalizedRegionName.includes(fav.name) ||
                (fav.id === 'A' && rawRegionName.includes('A')) ||
                (fav.id === 'B' && rawRegionName.includes('B'))
            );
            
            if (region) {
                region.available_spots = available;
                region.total_spots = total;
            }
        }

        // 更新UI显示空位状态
        updateFavoriteUI();
    }

    // 更新收藏UI
    function updateFavoriteUI() {
        if (!favoriteContainer) return;

        // 清空容器
        favoriteContainer.innerHTML = '';

        if (favoriteRegions.length === 0) {
            favoriteContainer.innerHTML = '<p class="text-gray-500">暂无收藏的停车位区域</p>';
            return;
        }

        // 创建收藏列表
        const favoriteList = document.createElement('ul');
        favoriteList.className = 'space-y-2';

        favoriteRegions.forEach(favorite => {
            const listItem = document.createElement('li');
            listItem.className = 'flex justify-between items-center p-2 bg-gray-50 rounded-lg';

            const regionName = document.createElement('span');
            regionName.textContent = favorite.name;
            regionName.className = 'font-medium';

            const container = document.createElement('div');
            container.className = 'flex items-center space-x-4';

            // 如果有空位状态信息，创建并显示状态标签
            if (favorite.available_spots !== undefined && favorite.total_spots !== undefined) {
                const statusBadge = document.createElement('span');
                statusBadge.textContent = `空 ${favorite.available_spots}/${favorite.total_spots}`;
                
                // 计算空位数比例，根据比例设置不同颜色
                const occupancyRatio = favorite.available_spots / favorite.total_spots;
                let bgColor;
                if (occupancyRatio > 0.5) {
                    // 空位较多（超过50%）- 绿色
                    bgColor = 'bg-green-500';
                } else if (occupancyRatio > 0) {
                    // 有空位但不多（1-50%）- 黄色
                    bgColor = 'bg-yellow-500';
                } else {
                    // 无空位 - 红色
                    bgColor = 'bg-red-500';
                }
                
                // 添加样式确保所有span对齐并保持一致的宽度
                statusBadge.className = `min-w-[80px] text-center px-3 py-1 rounded-full text-white font-medium text-sm ${bgColor}`;
                container.appendChild(statusBadge);
            }

            const deleteBtn = document.createElement('button');
            deleteBtn.textContent = '取消收藏';
            deleteBtn.className = 'text-red-500 hover:text-red-700 text-sm';
            deleteBtn.addEventListener('click', () => deleteFavoriteRegion(favorite.region_id));

            listItem.appendChild(regionName);
            listItem.appendChild(container);
            listItem.appendChild(deleteBtn);
            favoriteList.appendChild(listItem);
        });

        favoriteContainer.appendChild(favoriteList);
    }

    // 按Enter键发送文本
    textInput.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            const text = textInput.value.trim();
            if (text) {
                // 检查是否是订阅命令 (增强版匹配)
        const isSubscribeCommand = /订阅.*(车位|停车|状态)/i.test(text) || /(车位|停车|状态).*订阅/i.test(text);
        if (isSubscribeCommand) {
            // 提取区域ID
            let regionId = 'A'; // 默认区域A
            if (text.includes('区域B') || text.includes('b区') || text.includes('B区')) {
                regionId = 'B';
            }
            if (text.includes('服装界路南侧临时停车点')) {
                regionId = '服装界路南侧临时停车点';
            }
            if (text.includes('公司北')) {
                regionId = '公司北侧';
            }
            if (text.includes('公司南')) {
                regionId = '公司南侧';
            }
            if (text.includes('公司西')) {
                regionId = '公司西侧';
            }
            console.log('识别到订阅命令，调用本地订阅接口');
            subscribeParkingStatus(regionId);
            textInput.value = '';
            return;
        } else if (text.includes('取消') && (text.includes('订阅') || text.includes('车位') || text.includes('停车'))) {
            unsubscribeParkingStatus();
            outputContainer.innerHTML = '<p>已取消车位状态订阅</p>';
            textInput.value = '';
            return;
        }

                // 处理普通命令
                processCommand(text);
                textInput.value = '';
            }
        }
    });

    // 发送文本按钮点击事件
    sendTextBtn.addEventListener('click', function() {
        const text = textInput.value.trim();
        if (text) {
            // 检查是否是订阅命令 (增强版匹配)
        const isSubscribeCommand = /(订阅|留意|监控|看着点).*(车位|停车|状态)/i.test(text) || /(车位|停车|状态).*(订阅|留意|监控|看着点)/i.test(text);
        if (isSubscribeCommand) {
            // 提取区域ID
            let regionId = 'A'; // 默认区域A
            if (text.includes('区域B') || text.includes('b区') || text.includes('B区')) {
                regionId = 'B';
            }
            console.log('识别到订阅命令，调用本地订阅接口');
            subscribeParkingStatus(regionId);
            textInput.value = '';
            return;
        } else if (text.includes('取消') && (text.includes('订阅') || text.includes('车位') || text.includes('停车'))) {
            unsubscribeParkingStatus();
            outputContainer.innerHTML = '<p>已取消车位状态订阅</p>';
            textInput.value = '';
            return;
        }

            // 处理普通命令
            processCommand(text);
            textInput.value = '';
        }
    });

    // 语音输入
    let recognition;
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
        recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
        recognition.continuous = false;
        recognition.interimResults = false;
        recognition.lang = 'zh-CN';

        voiceInputBtn.addEventListener('click', function() {
            try {
                recognition.start();
                voiceInputBtn.classList.add('bg-primary');
                voiceInputBtn.classList.add('text-white');
                voiceInputBtn.classList.remove('bg-primary/10');
                voiceInputBtn.innerHTML = '<i class="fa fa-microphone text-3xl mb-2"></i><span class="text-sm font-medium">正在录音...</span>';
            } catch (error) {
                showError('语音识别初始化失败: ' + error.message);
            }
        });

        recognition.onresult = function(event) {
            const speechResult = event.results[0][0].transcript;
            textInput.value = speechResult;

            // 检查是否是订阅命令 (增强版匹配)
            const isSubscribeCommand = /订阅.*(车位|停车|状态)/i.test(speechResult) || /(车位|停车|状态).*订阅/i.test(speechResult);
            if (isSubscribeCommand) {
                // 提取区域ID
                let regionId = 'A'; // 默认区域A
                if (speechResult.includes('区域B') || speechResult.includes('b区') || speechResult.includes('B区')) {
                    regionId = 'B';
                }
                console.log('识别到订阅命令，调用本地订阅接口');
                subscribeParkingStatus(regionId);
            } else if (speechResult.includes('取消') && (speechResult.includes('订阅') || speechResult.includes('车位') || speechResult.includes('停车'))) {
                unsubscribeParkingStatus();
                outputContainer.innerHTML = '<p>已取消车位状态订阅</p>';
            } else {
                // 处理普通命令
                processCommand(speechResult);
            }
        };

        recognition.onend = function() {
            voiceInputBtn.classList.remove('bg-primary');
            voiceInputBtn.classList.remove('text-white');
            voiceInputBtn.classList.add('bg-primary/10');
            voiceInputBtn.innerHTML = '<i class="fa fa-microphone text-3xl mb-2"></i><span class="text-sm font-medium">语音输入</span>';
        };

        recognition.onerror = function(event) {
            showError('语音识别错误: ' + event.error);
            voiceInputBtn.classList.remove('bg-primary');
            voiceInputBtn.classList.remove('text-white');
            voiceInputBtn.classList.add('bg-primary/10');
            voiceInputBtn.innerHTML = '<i class="fa fa-microphone text-3xl mb-2"></i><span class="text-sm font-medium">语音输入</span>';
        };
    } else {
        voiceInputBtn.disabled = true;
        voiceInputBtn.classList.add('opacity-50');
        voiceInputBtn.classList.add('cursor-not-allowed');
        voiceInputBtn.title = '您的浏览器不支持语音识别';
    }

    /**
     * 处理用户命令并调用Dify工作流
     * @param {string} command - 用户输入的命令
     */
    function processCommand(command) {
        // 1. 显示加载状态
        outputContainer.innerHTML = '<div class="loading-spinner"></div><p class="text-center text-gray-500">处理中...</p>';
        audioContainer.classList.add('hidden');

        // 2. 检查是否需要添加地理位置
        let processedCommand = command;
        const nearbyPattern = /帮我看看附近的停车位/i;

        if (nearbyPattern.test(command)) {
            if (locationObtained && userLocation) {
                // 如果已获取地理位置，则添加到命令中
                processedCommand = command.replace(nearbyPattern, `帮我看看${userLocation}附近的停车位`);
                console.log('添加地理位置后的命令:', processedCommand);
            } else if (!locationObtained) {
                // 如果正在获取地理位置，设置有限次数的重试
                let retryCount = 0;
                const maxRetries = 3;
                const retryInterval = setInterval(() => {
                    retryCount++;
                    if (locationObtained) {
                        clearInterval(retryInterval);
                        processCommand(command);
                    } else if (retryCount >= maxRetries) {
                        clearInterval(retryInterval);
                        outputContainer.innerHTML = '<p class="text-red-500">获取地理位置超时，请确保已授予位置权限并检查网络连接</p>';
                    } else {
                        outputContainer.innerHTML = `<p class="text-yellow-500">正在获取您的地理位置，请稍候...(${retryCount}/${maxRetries})</p>`;
                    }
                }, 2000);
                return;
            } else {
                // 如果获取地理位置失败，则提示用户
                outputContainer.innerHTML = '<p class="text-yellow-500">无法获取您的地理位置，请尝试输入具体地点</p>';
                return;
            }
        }

        // 3. 构造请求体，完全参照Dify官方文档
        const requestBody = {
            inputs: {
                user_query: processedCommand, // 将处理后的命令作为工作流的输入
            },
            response_mode: "blocking", // 采用阻塞模式获取最终结果
            user: "web-user-123" // 用户标识，可自定义
        };

        // 3. 发送API请求
        fetch(DIFY_API_ENDPOINT, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${DIFY_API_KEY}` // 文档中要求的认证头
            },
            body: JSON.stringify(requestBody)
        })
        .then(response => {
            if (!response.ok) {
                // 如果API返回非200状态码，抛出错误
                return response.json().then(errorData => {
                    throw new Error('API请求失败: ' + (errorData.message || response.statusText));
                });
            }
            return response.json();
        })
        .then(result => {
            // 4. 成功后处理Dify返回的数据，增加错误检查
            const responseText = result.data?.outputs?.text || '';
            
            // 按照您提供的实际输出格式，正确解析 audio_url，增加错误检查
            let audioUrl = null;
            if (result.data?.outputs?.audio_url && Array.isArray(result.data.outputs.audio_url) && result.data.outputs.audio_url.length > 0) {
                 audioUrl = result.data.outputs.audio_url[0].presigned_url;
            }

            // 更新网页界面
            outputContainer.innerHTML = `<p>${responseText || '处理完成，但未返回文本结果。'}</p>`;
            if (audioUrl) {
                audioPlayer.src = audioUrl;
                audioContainer.classList.remove('hidden');
                audioPlayer.play();
            } else if (responseText) {
                // 如果没有音频URL，但有文本，可以使用浏览器内置的语音合成
                const utterance = new SpeechSynthesisUtterance(responseText);
                utterance.lang = 'zh-CN';
                speechSynthesis.speak(utterance);
            }
        })
        .catch(error => {
            // 5. 捕获并显示错误
            showError('处理失败: ' + error.message);
            console.error('Error:', error); // 在控制台输出详细错误信息
        });
    }

    // 显示错误信息
    function showError(message) {
        outputContainer.innerHTML = `
            <div class="text-red-500 p-3 bg-red-50 rounded-lg">
                <i class="fa fa-exclamation-circle mr-2"></i>${message}
            </div>
        `;
        // 确保隐藏音频播放器
        audioContainer.classList.add('hidden');
    }

    // 订阅车位状态变化
    function subscribeParkingStatus(regionId) {
        // 先取消之前的订阅和定时器
        unsubscribeParkingStatus();

        // 显示加载状态
        outputContainer.innerHTML = '<div class="loading-spinner"></div><p class="text-center text-gray-500">正在订阅车位状态...</p>';

        // 发送订阅请求
        // 确认URL正确性
        const subscribeUrl = `http://localhost:8002/get/subscribe/parking-status/${regionId}`;
        //const subscribeUrl = `http://localhost:8002/get/subscribe/parking-status/${regionId}`;
        console.log('发送订阅请求到:', subscribeUrl);
        fetch(subscribeUrl, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json'
            }
        })
        .then(response => {
            if (!response.ok) {
                throw new Error('订阅失败: ' + response.statusText);
            }
            return response.json();
        })
        .then(result => {
            parkingSubscriptionId = result.subscription_id;
            outputContainer.innerHTML = `<p>成功订阅区域 ${regionId} 的车位状态变化，订阅ID: ${parkingSubscriptionId}</p>`;

            // 启动定期检查
            statusCheckTimer = setInterval(checkParkingStatus, STATUS_CHECK_INTERVAL);
            console.log('已启动车位状态检查定时器，间隔: ' + STATUS_CHECK_INTERVAL + 'ms');

            // 播放订阅成功的语音
            const utterance = new SpeechSynthesisUtterance(`成功订阅区域 ${regionId} 的车位状态变化`);
            utterance.lang = 'zh-CN';
            speechSynthesis.speak(utterance);
        })
        .catch(error => {
            showError('订阅失败: ' + error.message);
        });
    }

    // 检查车位状态变化
    function checkParkingStatus() {
        if (!parkingSubscriptionId) {
            console.warn('没有活动的车位状态订阅');
            return;
        }
        fetch(`http://localhost:8002/check/parking-status/${parkingSubscriptionId}`, {
        //fetch(`http://localhost:8002/check/parking-status/${parkingSubscriptionId}`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json'
            }
        })
        .then(response => {
            if (!response.ok) {
                throw new Error('检查车位状态失败: ' + response.statusText);
            }
            return response.json();
        })
        .then(result => {
            console.log('车位状态检查结果:', result);

            if (result.status === 'changed') {
                let message = '';
                if (result.change_type === 'decrease') {
                    message = `区域 ${result.region_id} 的车位数量减少了 ${result.change_count} 个，当前可用车位: ${result.current_available}`;
                    if (result.current_available === 0) {
                        message += '，已无可用车位，请另寻他处';
                    }
                } else if (result.change_type === 'increase') {
                    message = `区域 ${result.region_id} 的车位数量增加了 ${result.change_count} 个，当前可用车位: ${result.current_available}`;
                }

                // 更新UI
            outputContainer.innerHTML += `<div class="status-change p-3 bg-blue-50 rounded-lg mt-2">${new Date().toLocaleTimeString()}: ${message}</div>`;
            outputContainer.scrollTop = outputContainer.scrollHeight;

                // 播放语音播报
                const utterance = new SpeechSynthesisUtterance(message);
                utterance.lang = 'zh-CN';
                speechSynthesis.speak(utterance);
            }
        })
        .catch(error => {
            console.error('检查车位状态时发生错误:', error);
        });
    }

    // 取消车位状态订阅
    function unsubscribeParkingStatus() {
        if (statusCheckTimer) {
            clearInterval(statusCheckTimer);
            statusCheckTimer = null;
            console.log('已停止车位状态检查定时器');
        }

        parkingSubscriptionId = null;
    }

    // 在页面卸载时取消订阅
    window.addEventListener('beforeunload', unsubscribeParkingStatus);

    // 添加动画效果
    document.querySelectorAll('button').forEach(button => {
        button.addEventListener('mouseenter', function() {
            this.classList.add('scale-105');
        });
        button.addEventListener('mouseleave', function() {
            this.classList.remove('scale-105');
        });
    });

    // 添加车位状态变化样式
    const style = document.createElement('style');
    style.textContent = `
        .status-change {
            transition: all 0.3s ease;
            border-left: 4px solid #3b82f6;
        }
        .status-change:hover {
            transform: translateX(5px);
        }
        
        /* 液态玻璃按钮动画 */
        .liquid-glass-button {
            transition: all 0.3s cubic-bezier(0.25, 0.1, 0.25, 1);
        }
        
        .liquid-glass-button:hover {
            transform: translateY(-2px);
        }
        
        .liquid-glass-button:active {
            transform: scale(0.97);
        }
    `;
    document.head.appendChild(style);
});
