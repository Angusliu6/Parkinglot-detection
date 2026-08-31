import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/bottom_navigation_provider.dart';
import '../pages/home_page.dart';
import '../pages/parking_detection_page.dart';
import '../pages/favorite_spots_page.dart';
import '../pages/profile_page.dart';

/// 底部导航栏组件
class BottomNavigationBarWidget extends StatefulWidget {
  const BottomNavigationBarWidget({super.key});

  @override
  State<BottomNavigationBarWidget> createState() => _BottomNavigationBarWidgetState();
}

class _BottomNavigationBarWidgetState extends State<BottomNavigationBarWidget> {
  // 定义导航项对应的页面
  final List<Widget> _pages = [
    const HomePage(),
    const ParkingDetectionPage(),
    const FavoriteSpotsPage(),
    const ProfilePage(),
  ];

  @override
  Widget build(BuildContext context) {
    return Consumer<BottomNavigationProvider>(
      builder: (context, provider, child) {
        return Scaffold(
          body: _pages[provider.currentIndex],
          bottomNavigationBar: BottomNavigationBar(
            currentIndex: provider.currentIndex,
            onTap: (index) => provider.updateIndex(index),
            type: BottomNavigationBarType.fixed,
            selectedItemColor: Theme.of(context).primaryColor,
            unselectedItemColor: Colors.grey,
            showUnselectedLabels: true,
            items: const [
              BottomNavigationBarItem(
                icon: Icon(Icons.home),
                label: '首页',
              ),
              BottomNavigationBarItem(
                icon: Icon(Icons.search),
                label: '检测',
              ),
              BottomNavigationBarItem(
                icon: Icon(Icons.favorite),
                label: '收藏',
              ),
              BottomNavigationBarItem(
                icon: Icon(Icons.person),
                label: '我的',
              ),
            ],
          ),
        );
      },
    );
  }
}