import 'package:geolocator/geolocator.dart';

/// 模拟地理位置服务类，用于Web平台
class MockLocationService {
  /// 模拟获取用户当前位置（返回固定坐标）
  Future<Position> getUserLocation() async {
    // 返回一个模拟的位置（例如北京市中心）
    return Position(
      latitude: 39.9042,
      longitude: 116.4074,
      timestamp: DateTime.now(),
      accuracy: 50.0,
      altitude: 0,
      heading: 0,
      speed: 0,
      speedAccuracy: 0,
      altitudeAccuracy: 0,
      headingAccuracy: 0,
    );
  }

  /// 计算两个坐标之间的距离（米）
  double calculateDistance(double startLatitude, double startLongitude,
      double endLatitude, double endLongitude) {
    // 简单实现，实际项目中可以使用Haversine公式
    const double earthRadius = 6371000; // 地球半径（米）
    final dLat = (endLatitude - startLatitude) * (3.1415926535 / 180);
    final dLon = (endLongitude - startLongitude) * (3.1415926535 / 180);
    final a = 
        (sin(dLat/2) * sin(dLat/2)) +
        (cos(startLatitude * (3.1415926535 / 180)) * 
         cos(endLatitude * (3.1415926535 / 180)) * 
         sin(dLon/2) * sin(dLon/2));
    final c = 2 * atan2(sqrt(a), sqrt(1-a));
    return earthRadius * c;
  }

  /// 模拟监听位置变化
  Stream<Position> listenToLocationChanges() {
    // 创建一个模拟的位置流
    return Stream.periodic(const Duration(seconds: 5), (count) {
      return Position(
        latitude: 39.9042 + (count * 0.0001),
        longitude: 116.4074 + (count * 0.0001),
        timestamp: DateTime.now(),
        accuracy: 50.0,
        altitude: 0,
        heading: 0,
        speed: 0,
        speedAccuracy: 0,
        altitudeAccuracy: 0,
        headingAccuracy: 0,
      );
    });
  }
}