import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// 主题提供者类，管理应用的明暗主题切换
class ThemeProvider with ChangeNotifier {
  bool _isDarkMode = false;

  ThemeProvider() {
    // 初始化时从本地存储读取主题设置
    _loadThemePreference();
  }

  /// 获取当前是否为暗黑模式
  bool get isDarkMode => _isDarkMode;

  /// 切换主题模式
  void toggleTheme() {
    _isDarkMode = !_isDarkMode;
    // 保存主题设置到本地存储
    _saveThemePreference();
    notifyListeners();
  }

  /// 切换暗黑模式（兼容旧调用）
  void toggleDarkMode() {
    toggleTheme();
  }

  /// 设置主题模式
  void setTheme(bool isDarkMode) {
    _isDarkMode = isDarkMode;
    // 保存主题设置到本地存储
    _saveThemePreference();
    notifyListeners();
  }

  /// 从本地存储加载主题设置
  Future<void> _loadThemePreference() async {
    final prefs = await SharedPreferences.getInstance();
    _isDarkMode = prefs.getBool('isDarkMode') ?? false;
    notifyListeners();
  }

  /// 保存主题设置到本地存储
  Future<void> _saveThemePreference() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setBool('isDarkMode', _isDarkMode);
  }
}