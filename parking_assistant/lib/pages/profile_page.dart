import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/auth_provider.dart';
import '../providers/theme_provider.dart';
import 'login_page.dart';

/// 用户资料页面组件
class ProfilePage extends StatefulWidget {
  const ProfilePage({super.key});

  @override
  State<ProfilePage> createState() => _ProfilePageState();
}

class _ProfilePageState extends State<ProfilePage> {
  @override
  Widget build(BuildContext context) {
    final authProvider = Provider.of<AuthProvider>(context);
    final themeProvider = Provider.of<ThemeProvider>(context);
    final user = authProvider.currentUser;

    return Scaffold(
      appBar:
      AppBar(
        title: const Text('个人资料'),
        actions: [
          IconButton(
            icon: Icon(
              themeProvider.isDarkMode ? Icons.light_mode : Icons.dark_mode,
            ),
            onPressed: () {
              themeProvider.toggleDarkMode();
            },
            tooltip: themeProvider.isDarkMode ? '切换到浅色模式' : '切换到深色模式',
          ),
        ],
      ),

      body:
      SingleChildScrollView(
        child:
        Column(
          children:
          [
            // 用户信息卡片
            Card(
              elevation: 4,
              margin: const EdgeInsets.all(16),
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(16),
              ),
              child:
              Padding(
                padding: const EdgeInsets.all(16),
                child:
                Column(
                  children:
                  [
                    // 用户头像
                    const CircleAvatar(
                      radius: 60,
                      backgroundImage:
                      NetworkImage(
                        'https://picsum.photos/200/200?random=1',
                      ),
                      child:
                      Align(
                        alignment: Alignment.bottomRight,
                        child:
                        Container(
                          decoration:
                          const BoxDecoration(
                            color: Colors.blue,
                            shape: BoxShape.circle,
                          ),
                          child:
                          const Icon(
                            Icons.edit,
                            color: Colors.white,
                            size: 20,
                          ),
                        ),
                      ),
                    ),

                    const SizedBox(height: 16),

                    // 用户名
                    Text(
                      user?.name ?? '未设置',
                      style:
                      const TextStyle(
                        fontSize: 24,
                        fontWeight: FontWeight.bold,
                      ),
                    ),

                    const SizedBox(height: 8),

                    // 用户邮箱
                    Text(
                      user?.email ?? '',
                      style:
                      TextStyle(
                        fontSize: 16,
                        color: Theme.of(context).textTheme.bodyMedium?.color,
                      ),
                    ),

                    const SizedBox(height: 16),

                    // 编辑个人信息按钮
                    ElevatedButton(
                      onPressed: () {
                        // 编辑个人信息功能 - 开发中
                        ScaffoldMessenger.of(context).showSnackBar(
                          const SnackBar(content: Text('编辑功能开发中')),
                        );
                      },
                      child:
                      const Text('编辑个人信息'),
                      style:
                      ElevatedButton.styleFrom(
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(8),
                        ),
                        minimumSize: const Size(double.infinity, 48),
                      ),
                    ),
                  ],
                ),
              ),
            ),

            // 使用统计卡片
            Card(
              elevation: 4,
              margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(16),
              ),
              child:
              Padding(
                padding: const EdgeInsets.all(16),
                child:
                Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children:
                  [
                    const Text(
                      '使用统计',
                      style:
                      TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                      ),
                    ),

                    const SizedBox(height: 16),

                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceAround,
                      children:
                      [
                        _buildStatCard('已收藏', '12'),
                        _buildStatCard('已使用', '35'),
                        _buildStatCard('历史记录', '56'),
                      ],
                    ),
                  ],
                ),
              ),
            ),

            // 设置选项
            Card(
              elevation: 4,
              margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(16),
              ),
              child:
              Column(
                children:
                [
                  _buildSettingItem(
                    icon: Icons.notifications,
                    title: '通知设置',
                    onTap: () {
                      ScaffoldMessenger.of(context).showSnackBar(
                        const SnackBar(content: Text('通知设置开发中')),
                      );
                    },
                  ),

                  _buildSettingItem(
                    icon: Icons.payment,
                    title: '支付方式',
                    onTap: () {
                      ScaffoldMessenger.of(context).showSnackBar(
                        const SnackBar(content: Text('支付方式开发中')),
                      );
                    },
                  ),

                  _buildSettingItem(
                    icon: Icons.help_center,
                    title: '帮助中心',
                    onTap: () {
                      ScaffoldMessenger.of(context).showSnackBar(
                        const SnackBar(content: Text('帮助中心开发中')),
                      );
                    },
                  ),

                  _buildSettingItem(
                    icon: Icons.info,
                    title: '关于我们',
                    onTap: () {
                      ScaffoldMessenger.of(context).showSnackBar(
                        const SnackBar(content: Text('关于我们开发中')),
                      );
                    },
                  ),
                ],
              ),
            ),

            // 登出按钮
            Container(
              margin: const EdgeInsets.all(16),
              width: double.infinity,
              child:
              ElevatedButton(
                onPressed: () {
                  showDialog(
                    context: context,
                    builder: (context) =>
                    AlertDialog(
                      title: const Text('确认登出'),
                      content: const Text('确定要退出登录吗？'),
                      actions: [
                        TextButton(
                          onPressed: () {
                            Navigator.pop(context);
                          },
                          child: const Text('取消'),
                        ),

                        TextButton(
                          onPressed: () async {
                            await authProvider.logout();
                            Navigator.pushReplacement(
                              context,
                              MaterialPageRoute(builder: (context) => const LoginPage()),
                            );
                          },
                          child: const Text('登出'),
                        ),
                      ],
                    ),
                  );
                },
                style:
                ElevatedButton.styleFrom(
                  backgroundColor: Colors.red,
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(8),
                  ),
                  minimumSize: const Size(double.infinity, 48),
                ),
                child:
                const Text('退出登录'),
              ),
            ),
          ],
        ),
      ),
    );
  }

  /// 构建统计卡片
  Widget _buildStatCard(String title, String value) {
    return Column(
      children:
      [
        Text(
          value,
          style:
          const TextStyle(
            fontSize: 24,
            fontWeight: FontWeight.bold,
          ),
        ),

        const SizedBox(height: 4),

        Text(
          title,
          style:
          TextStyle(
            fontSize: 14,
            color: Theme.of(context).textTheme.bodyMedium?.color,
          ),
        ),
      ],
    );
  }

  /// 构建设置项
  Widget _buildSettingItem({
    required IconData icon,
    required String title,
    required VoidCallback onTap,
  }) {
    return InkWell(
      onTap: onTap,
      child:
      Padding(
        padding: const EdgeInsets.all(16),
        child:
        Row(
          children:
          [
            Icon(icon),
            const SizedBox(width: 16),
            Text(title),
            const Spacer(),
            const Icon(Icons.chevron_right),
          ],
        ),
      ),
    );
  }
}