import 'package:shared_preferences/shared_preferences.dart';

/// 存储服务类，用于处理本地数据持久化
class StorageService {
  late SharedPreferences _prefs;

  /// 初始化SharedPreferences
  Future<void> init() async {
    _prefs = await SharedPreferences.getInstance();
  }

  /// 保存字符串值
  Future<bool> saveString(String key, String value) async {
    return await _prefs.setString(key, value);
  }

  /// 获取字符串值
  String? getString(String key) {
    return _prefs.getString(key);
  }

  /// 保存布尔值
  Future<bool> saveBool(String key, bool value) async {
    return await _prefs.setBool(key, value);
  }

  /// 获取布尔值
  bool? getBool(String key) {
    return _prefs.getBool(key);
  }

  /// 保存整数值
  Future<bool> saveInt(String key, int value) async {
    return await _prefs.setInt(key, value);
  }

  /// 获取整数值
  int? getInt(String key) {
    return _prefs.getInt(key);
  }

  /// 删除指定键的值
  Future<bool> remove(String key) async {
    return await _prefs.remove(key);
  }

  /// 清除所有存储的数据
  Future<bool> clear() async {
    return await _prefs.clear();
  }
}