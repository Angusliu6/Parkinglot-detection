import 'package:flutter/material.dart';
import 'pages/home_page.dart';
import 'pages/login_page.dart';
import 'pages/register_page.dart';
import 'pages/parking_detail_page.dart';
import 'pages/parking_detection_page.dart';
import 'pages/favorite_spots_page.dart';
import 'pages/user_profile_page.dart';
import 'pages/forgot_password_page.dart';
import 'models/parking_spot.dart';

/// 应用路由管理类
class AppRoutes {
  /// 初始路由
  static const String initialRoute = '/';

  /// 首页路由
  static const String home = '/home';

  /// 登录页路由
  static const String login = '/login';

  /// 注册页路由
  static const String register = '/register';

  /// 忘记密码页路由
  static const String forgotPassword = '/forgot-password';

  /// 停车位详情页路由
  static const String parkingDetail = '/parking-detail';

  /// 停车位检测页路由
  static const String parkingDetection = '/detection';

  /// 收藏停车位页路由
  static const String favoriteSpots = '/favorites';

  /// 用户资料页路由
  static const String userProfile = '/profile';

  /// 路由生成器
  static Route<dynamic> generateRoute(RouteSettings settings) {
    switch (settings.name) {
      case initialRoute:
      case home:
        return MaterialPageRoute(builder: (_) => const HomePage());

      case login:
        return MaterialPageRoute(builder: (_) => const LoginPage());

      case register:
        return MaterialPageRoute(builder: (_) => const RegisterPage());

      case forgotPassword:
        return MaterialPageRoute(builder: (_) => const ForgotPasswordPage());

      case parkingDetail:
        // 传递停车位参数
        final ParkingSpot spot = settings.arguments as ParkingSpot;
        return MaterialPageRoute(
          builder: (_) => ParkingDetailPage(spot: spot),
        );

      case parkingDetection:
        return MaterialPageRoute(builder: (_) => const ParkingDetectionPage());

      case favoriteSpots:
        return MaterialPageRoute(builder: (_) => const FavoriteSpotsPage());

      case userProfile:
        return MaterialPageRoute(builder: (_) => const UserProfilePage());

      default:
        // 未知路由，返回404页面
        return MaterialPageRoute(
          builder: (_) => Scaffold(
            appBar: AppBar(title: const Text('404')),
            body: const Center(child: Text('页面不存在')),
          ),
        );
    }
  }
}