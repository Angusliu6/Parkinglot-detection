class User {
  final String id;
  final String email;
  final String name;
  final String phoneNumber;
  final String profileImage;
  final List<String> favoriteRegions;

  User({
    required this.id,
    required this.email,
    required this.name,
    required this.phoneNumber,
    required this.profileImage,
    required this.favoriteRegions,
  });

  /// 从JSON数据创建User实例
  factory User.fromJson(Map<String, dynamic> json) {
    return User(
      id: json['id'] ?? '',
      email: json['email'] ?? '',
      name: json['name'] ?? '未命名用户',
      phoneNumber: json['phone_number'] ?? '',
      profileImage: json['profile_image'] ?? '',
      favoriteRegions: List<String>.from(json['favorite_regions'] ?? []),
    );
  }

  /// 将User实例转换为JSON数据
  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'email': email,
      'name': name,
      'phone_number': phoneNumber,
      'profile_image': profileImage,
      'favorite_regions': favoriteRegions,
    };
  }
  
  /// 创建一个新的User实例，允许修改部分属性
  User copyWith({
    String? id,
    String? email,
    String? name,
    String? phoneNumber,
    String? profileImage,
    List<String>? favoriteRegions,
  }) {
    return User(
      id: id ?? this.id,
      email: email ?? this.email,
      name: name ?? this.name,
      phoneNumber: phoneNumber ?? this.phoneNumber,
      profileImage: profileImage ?? this.profileImage,
      favoriteRegions: favoriteRegions ?? this.favoriteRegions,
    );
  }
}