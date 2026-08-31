document.addEventListener('DOMContentLoaded', function() {
    // 获取页面元素
    const loginTab = document.getElementById('login-tab');
    const registerTab = document.getElementById('register-tab');
    const loginForm = document.getElementById('login-form');
    const registerForm = document.getElementById('register-form');
    const switchToRegister = document.getElementById('switch-to-register');
    const switchToLogin = document.getElementById('switch-to-login');
    const loginBtn = document.getElementById('login-btn');
    const registerBtn = document.getElementById('register-btn');
    const findSpotBtn = document.getElementById('find-spot-btn');
    const authBtn = document.getElementById('auth-btn');
    const aiBtn = document.getElementById('ai-btn');

    // 登录表单元素
    const loginUsername = document.getElementById('login-username');
    const loginPassword = document.getElementById('login-password');

    // 注册表单元素
    const registerUsername = document.getElementById('register-username');
    const registerEmail = document.getElementById('register-email');
    const registerPassword = document.getElementById('register-password');
    const registerConfirmPassword = document.getElementById('register-confirm-password');
    const registerCode = document.getElementById('register-code');
    const sendCodeBtn = document.getElementById('send-code-btn');

    /**
     * 切换到登录表单
     */
    function showLoginForm() {
        loginForm.classList.remove('hidden');
        registerForm.classList.add('hidden');
        loginTab.classList.add('border-b-2', 'border-white');
        loginTab.classList.remove('text-opacity-70');
        registerTab.classList.remove('border-b-2', 'border-white');
        registerTab.classList.add('text-opacity-70');
    }

    /**
     * 切换到注册表单
     */
    function showRegisterForm() {
        registerForm.classList.remove('hidden');
        loginForm.classList.add('hidden');
        registerTab.classList.add('border-b-2', 'border-white');
        registerTab.classList.remove('text-opacity-70');
        loginTab.classList.remove('border-b-2', 'border-white');
        loginTab.classList.add('text-opacity-70');
    }

    /**
     * 验证邮箱格式
     * @param {string} email - 邮箱地址
     * @returns {boolean} - 是否有效
     */
    function validateEmail(email) {
        const re = /^[\w-]+(\.[\w-]+)*@([\w-]+\.)+[a-zA-Z]{2,7}$/;
        return re.test(String(email).toLowerCase());
    }

    /**
     * 获取所有用户
     * @returns {Array} - 用户数组
     */
    function getUsers() {
        const users = localStorage.getItem('users');
        return users ? JSON.parse(users) : [];
    }

    /**
     * 保存用户
     * @param {Array} users - 用户数组
     */
    function saveUsers(users) {
        localStorage.setItem('users', JSON.stringify(users));
    }

    /**
     * 处理注册功能
     */
    function handleRegister() {
        const username = registerUsername.value.trim();
        const email = registerEmail.value.trim();
        const password = registerPassword.value.trim();
        const confirmPassword = registerConfirmPassword.value.trim();
        const code = registerCode.value.trim();
        const now = Date.now();

        // 验证表单
        if (!username || !email || !password || !confirmPassword || !code) {
            alert('请填写所有字段');
            return;
        }

        if (username.length < 3 || username.length > 20) {
            alert('账号长度应在3-20个字符之间');
            return;
        }

        if (!validateEmail(email)) {
            alert('请输入有效的邮箱地址');
            return;
        }

        if (password.length < 6) {
            alert('密码长度不能少于6个字符');
            return;
        }

        if (password !== confirmPassword) {
            alert('两次输入的密码不一致');
            return;
        }

        // 调用后端API验证验证码
        fetch('http://172.20.10.4:8000/api/verify-code', {
        //fetch('http://localhost:8000/api/verify-code', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ email: email, code: code })
        })
        .then(response => {
            if (!response.ok) {
                throw new Error('验证码验证失败');
            }
            return response.json();
        })
        .then(verifyData => {
            // 验证码验证成功，继续注册流程
            // 检查用户是否已存在
            const users = getUsers();
            const usernameExists = users.some(user => user.username === username);
            const emailExists = users.some(user => user.email === email);

            if (usernameExists) {
                alert('该账号已被注册');
                return;
            }

            if (emailExists) {
                alert('该邮箱已被注册');
                return;
            }

            // 创建新用户
            const newUser = {
                username: username,
                email: email,
                password: password // 在实际应用中，应该加密密码
            };

            // 保存用户
            users.push(newUser);
            saveUsers(users);

            // 提示注册成功并切换到登录表单
            alert('注册成功，请登录');
            showLoginForm();

            // 清空注册表单
            registerUsername.value = '';
            registerEmail.value = '';
            registerPassword.value = '';
            registerConfirmPassword.value = '';
            registerCode.value = '';
        })
        .catch(error => {
            alert('验证码无效或已过期');
            console.error('验证码验证错误:', error);
        });
        // 上面的代码已经在验证码验证成功后的回调函数中实现
    }

    /**
     * 发送验证码
     */
    async function sendVerificationCode() {
        const email = registerEmail.value.trim();

        if (!email || !validateEmail(email)) {
            alert('请输入有效的邮箱地址');
            return;
        }

        // 检查邮箱是否已被注册
        const users = getUsers();
        const emailExists = users.some(user => user.email === email);

        if (emailExists) {
            alert('该邮箱已被注册');
            return;
        }

        try {
            // 调用后端API发送验证码，使用与前端相同的IP地址
            const response = await fetch('http://172.20.10.4:8000/api/send-code', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ email: email })
            });

            if (!response.ok) {
                throw new Error('发送验证码失败');
            }

            const data = await response.json();
            alert(data.message);

            // 倒计时功能
            let countdown = 60;
            sendCodeBtn.disabled = true;
            sendCodeBtn.textContent = `重新发送(${countdown}s)`;

            const timer = setInterval(() => {
                countdown--;
                sendCodeBtn.textContent = `重新发送(${countdown}s)`;

                if (countdown <= 0) {
                    clearInterval(timer);
                    sendCodeBtn.disabled = false;
                    sendCodeBtn.textContent = '发送验证码';
                }
            }, 1000);
        } catch (error) {
            alert('发送验证码失败：' + error.message);
        }
    }

    /**
     * 处理登录功能
     */
    function handleLogin() {
        const usernameOrEmail = loginUsername.value.trim();
        const password = loginPassword.value.trim();

        // 验证表单
        if (!usernameOrEmail || !password) {
            alert('请填写所有字段');
            return;
        }

        // 检查用户是否存在
        const users = getUsers();
        let user;

        // 尝试通过账号或邮箱登录
        if (validateEmail(usernameOrEmail)) {
            user = users.find(user => user.email === usernameOrEmail && user.password === password);
        } else {
            user = users.find(user => user.username === usernameOrEmail && user.password === password);
        }

        if (!user) {
            alert('账号/邮箱或密码错误');
            return;
        }

        // 登录成功
        localStorage.setItem('isLoggedIn', 'true');
        localStorage.setItem('currentUser', user.username);

        // 跳转到查询页面
        window.location.href = 'index.html';
    }

    /**
     * 处理查找停车位按钮点击事件
     */
    function handleFindSpot() {
        console.log('查找停车位按钮被点击');
        // 检查用户是否已登录
        if (localStorage.getItem('isLoggedIn') === 'true') {
            // 已登录，跳转到查询页面
            window.location.href = 'index.html';
        } else {
            // 未登录，提示用户先登录
            alert('请先登录以使用查找停车位功能');
        }
    }

    /**
     * 处理授权按钮点击事件
     */
    function handleAuth() {
        console.log('授权按钮被点击');
        // 这里可以实现授权相关功能
        alert('授权功能将在未来版本中提供');
    }

    /**
     * 处理AI按钮点击事件
     */
    function handleAI() {
        console.log('AI按钮被点击');
        // 这里可以实现AI相关功能
        alert('AI助手功能将在未来版本中提供');
    }

    // 添加事件监听器
    loginTab.addEventListener('click', showLoginForm);
    registerTab.addEventListener('click', showRegisterForm);
    switchToRegister.addEventListener('click', showRegisterForm);
    switchToLogin.addEventListener('click', showLoginForm);
    loginBtn.addEventListener('click', handleLogin);
    registerBtn.addEventListener('click', handleRegister);
    sendCodeBtn.addEventListener('click', sendVerificationCode);
    findSpotBtn.addEventListener('click', handleFindSpot);
    authBtn.addEventListener('click', handleAuth);
    aiBtn.addEventListener('click', handleAI);

    // 检查是否已登录
    if (localStorage.getItem('isLoggedIn') === 'true') {
        window.location.href = 'index.html';
    }

    // 检查登录状态
    function checkLoginStatus() {
        if (localStorage.getItem('isLoggedIn') === 'true') {
            // 已登录，跳转到查询页面
            window.location.href = 'index.html';
        }
    }

    // 页面加载时检查登录状态
    checkLoginStatus();
});