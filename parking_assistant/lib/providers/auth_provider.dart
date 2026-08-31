import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:parking_assistant/api/parking_api.dart';
import 'package:get_it/get_it.dart';
import 'package:parking_assistant/models/user.dart';

/// 认证提供者类，管理用户登录状态和身份验证
class AuthProvider with ChangeNotifier {
  bool _isLoggedIn = false;
  String? _userEmail;
  User? _currentUser;
  final ParkingApi _parkingApi = GetIt.instance<ParkingApi>();

  AuthProvider() {
    // 初始化时从本地存储读取登录状态
    _loadLoginStatus();
  }

  /// 获取当前登录状态
  bool get isLoggedIn => _isLoggedIn;

  /// 获取当前用户邮箱
  String? get userEmail => _userEmail;

  /// 获取当前用户信息
  User? get currentUser => _currentUser;

  /// 用户登录
  Future<bool> login(String email, String password) async {
    try {
      // 调用API进行登录验证
      final success = await _parkingApi.login(email, password);
      if (success) {
        _isLoggedIn = true;
        _userEmail = email;
        // 保存登录状态到本地存储
        _saveLoginStatus();
        notifyListeners();
        return true;
      }
      return false;
    } catch (e) {
      print('登录失败: $e');
      return false;
    }
  }

  /// 用户登出
  Future<void> logout() async {
    _isLoggedIn = false;
    _userEmail = null;
    _currentUser = null;
    // 清除本地存储中的登录状态
    _clearLoginStatus();
    notifyListeners();
  }

  /// 用户注册
  Future<bool> register(String email, String password, String name) async {
    try {
      // 调用API进行注册
      final success = await _parkingApi.register(email, password, name);
      if (success) {
        // 注册成功后自动登录
        return await login(email, password);
      }
      return false;
    } catch (e) {
      print('注册失败: $e');
      return false;
    }
  }

  /// 更新用户资料
  Future<bool> updateUserProfile(String name, String phone) async {
    try {
      if (_userEmail == null) return false;
      
      final success = await _parkingApi.updateUserProfile(
        _userEmail!, 
        name, 
        phone
      );
      
      if (success && _currentUser != null) {
        _currentUser = _currentUser!.copyWith(
          name: name,
          phone: phone,
        );
        notifyListeners();
      }
      return success;
    } catch (e) {
      print('更新用户资料失败: $e');
      return false;
    }
  }

  /// 发送验证码
  Future<bool> sendVerificationCode(String email) async {
    try {
      return await _parkingApi.sendVerificationCode(email);
    } catch (e) {
      print('发送验证码失败: $e');
      return false;
    }
  }

  /// 验证验证码
  Future<bool> verifyCode(String email, String code) async {
    try {
      return await _parkingApi.verifyCode(email, code);
    } catch (e) {
      print('验证验证码失败: $e');
      return false;
    }
  }

  /// 从本地存储加载登录状态
  Future<void> _loadLoginStatus() async {
    final prefs = await SharedPreferences.getInstance();
    _isLoggedIn = prefs.getBool('isLoggedIn') ?? false;
    _userEmail = prefs.getString('userEmail');
    notifyListeners();
  }

  /// 保存登录状态到本地存储
  Future<void> _saveLoginStatus() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setBool('isLoggedIn', _isLoggedIn);
    await prefs.setString('userEmail', _userEmail ?? '');
  }

  /// 清除本地存储中的登录状态
  Future<void> _clearLoginStatus() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('isLoggedIn');
    await prefs.remove('userEmail');
  }
}