import 'package:dio/dio.dart';
import '../models/parking_spot.dart';
import '../models/user.dart';

/// API通信类，负责与后端服务器进行交互
class ParkingApi {
  final Dio _dio = Dio();
  final String _baseUrl = 'http://localhost:8003'; // 后端API基础URL

  /// 构造函数，初始化Dio
  ParkingApi() {
    _dio.options = BaseOptions(
      baseUrl: _baseUrl,
      connectTimeout: const Duration(seconds: 5),
      receiveTimeout: const Duration(seconds: 3),
    );
  }

  /// 用户登录
  Future<bool> login(String email, String password) async {
    try {
      final response = await _dio.post(
        '/api/auth/login',
        data: {'email': email, 'password': password},
      );

      if (response.statusCode == 200) {
        // 保存token等信息
        String token = response.data['token'];
        _dio.options.headers['Authorization'] = 'Bearer $token';
        return true;
      } else {
        return false;
      }
    } catch (e) {
      print('登录请求异常: $e');
      throw Exception('登录失败，请检查网络或账号信息');
    }
  }

  /// 发送验证码
  Future<bool> sendVerificationCode(String email) async {
    try {
      final response = await _dio.post(
        '/api/auth/send-code',
        data: {'email': email},
      );

      return response.statusCode == 200;
    } catch (e) {
      print('发送验证码请求异常: $e');
      throw Exception('发送验证码失败，请稍后重试');
    }
  }

  /// 验证验证码
  Future<bool> verifyCode(String email, String code) async {
    try {
      final response = await _dio.post(
        '/api/auth/verify-code',
        data: {'email': email, 'code': code},
      );

      return response.statusCode == 200;
    } catch (e) {
      print('验证验证码请求异常: $e');
      throw Exception('验证码验证失败，请检查输入的验证码');
    }
  }

  /// 获取附近可用停车位
  Future<List<ParkingSpot>> getAvailableParkingSpots(double latitude, double longitude) async {
    try {
      final response = await _dio.get(
        '/api/parking/spots',
        queryParameters: {'lat': latitude, 'lng': longitude},
      );

      if (response.statusCode == 200) {
        List<dynamic> data = response.data;
        return data.map((json) => ParkingSpot.fromJson(json)).toList();
      } else {
        throw Exception('获取停车位信息失败');
      }
    } catch (e) {
      print('获取停车位请求异常: $e');
      throw Exception('无法获取停车位信息，请检查网络连接');
    }
  }

  /// 获取停车位占用情况报告
  Future<Map<String, dynamic>> getParkingOccupancyReport(String region) async {
    try {
      final response = await _dio.get(
        '/api/parking/occupancy-report',
        queryParameters: {'region': region},
      );

      if (response.statusCode == 200) {
        return response.data;
      } else {
        throw Exception('获取停车位占用报告失败');
      }
    } catch (e) {
      print('获取停车位占用报告请求异常: $e');
      throw Exception('无法获取停车位占用报告，请稍后重试');
    }
  }

  /// 收藏停车位
  Future<bool> favoriteParkingSpot(String spotId) async {
    try {
      final response = await _dio.post(
        '/api/parking/favorite',
        data: {'spot_id': spotId},
      );

      return response.statusCode == 200;
    } catch (e) {
      print('收藏停车位请求异常: $e');
      throw Exception('收藏停车位失败，请稍后重试');
    }
  }

  /// 获取用户收藏的停车位
  Future<List<ParkingSpot>> getUserFavoriteSpots() async {
    try {
      final response = await _dio.get('/api/parking/favorites');

      if (response.statusCode == 200) {
        List<dynamic> data = response.data;
        return data.map((json) => ParkingSpot.fromJson(json)).toList();
      } else {
        throw Exception('获取收藏停车位失败');
      }
    } catch (e) {
      print('获取收藏停车位请求异常: $e');
      throw Exception('无法获取收藏停车位，请检查网络连接');
    }
  }

  /// 用户注册
  Future<bool> register(String email, String password, String name) async {
    try {
      final response = await _dio.post(
        '/api/auth/register',
        data: {'email': email, 'password': password, 'name': name},
      );

      return response.statusCode == 201;
    } catch (e) {
      print('注册请求异常: $e');
      throw Exception('注册失败，请检查网络或输入信息');
    }
  }

  /// 更新用户资料
  Future<bool> updateUserProfile(String email, String name, String phone) async {
    try {
      final response = await _dio.put(
        '/api/users/profile',
        data: {'email': email, 'name': name, 'phone_number': phone},
      );

      return response.statusCode == 200;
    } catch (e) {
      print('更新用户资料请求异常: $e');
      throw Exception('更新用户资料失败，请稍后重试');
    }
  }
}