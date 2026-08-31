class ParkingSpot {
  final String id;
  final String name;
  final double latitude;
  final double longitude;
  final bool isOccupied;
  final String spotType;
  final int distance;
  final String region;
  final String imageUrl;
  final bool isFavorite;
  final double pricePerHour;

  ParkingSpot({
    required this.id,
    required this.name,
    required this.latitude,
    required this.longitude,
    required this.isOccupied,
    required this.spotType,
    required this.distance,
    required this.region,
    required this.imageUrl,
    required this.isFavorite,
    required this.pricePerHour,
  });

  /// 从JSON数据创建ParkingSpot实例
  factory ParkingSpot.fromJson(Map<String, dynamic> json) {
    return ParkingSpot(
      id: json['id'] ?? '',
      name: json['name'] ?? '未命名停车位',
      latitude: json['latitude']?.toDouble() ?? 0.0,
      longitude: json['longitude']?.toDouble() ?? 0.0,
      isOccupied: json['is_occupied'] ?? false,
      spotType: json['spot_type'] ?? '普通车位',
      distance: json['distance'] ?? 0,
      region: json['region'] ?? '未知区域',
      imageUrl: json['image_url'] ?? '',
      isFavorite: json['is_favorite'] ?? false,
      pricePerHour: json['price_per_hour']?.toDouble() ?? 0.0,
    );
  }

  /// 将ParkingSpot实例转换为JSON数据
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'name': name,
      'latitude': latitude,
      'longitude': longitude,
      'is_occupied': isOccupied,
      'spot_type': spotType,
      'distance': distance,
      'region': region,
      'image_url': imageUrl,
      'is_favorite': isFavorite,
      'price_per_hour': pricePerHour,
    };
  }
}