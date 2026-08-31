import 'package:flutter/foundation.dart';

/// 底部导航提供者类，用于管理底部导航的状态
class BottomNavigationProvider with ChangeNotifier {
  int _currentIndex = 0;

  /// 获取当前选中的索引
  int get currentIndex => _currentIndex;

  /// 更新选中的索引
  void updateIndex(int index) {
    _currentIndex = index;
    notifyListeners();
  }
}