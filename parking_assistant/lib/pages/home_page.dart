import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
// Web平台不需要直接导入geolocator，我们通过服务层抽象使用位置功能
import '../api/parking_api.dart';
import '../models/parking_spot.dart';
import '../providers/auth_provider.dart';
import '../providers/theme_provider.dart';
import '../services/location_service.dart';
import 'parking_detail_page.dart';

/// 主页面组件，显示停车位信息、地图和搜索功能
class HomePage extends StatefulWidget {
  const HomePage({super.key});

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  final ParkingApi _parkingApi = ParkingApi();
  final LocationService _locationService = LocationService();
  List<ParkingSpot> _parkingSpots = [];
  bool _isLoading = false;
  String _searchQuery = '';
  String _selectedRegion = '全部区域';
  List<String> _regions = ['全部区域', '市中心', '商业区', '住宅区', '工业区'];

  @override
  void initState() {
    super.initState();
    _loadNearbyParkingSpots();
  }

  /// 加载附近的停车位
  Future<void> _loadNearbyParkingSpots() async {
    setState(() {
      _isLoading = true;
    });

    try {
      // 获取用户位置
      Position position = await _locationService.getUserLocation();

      // 获取附近停车位
      List<ParkingSpot> spots = await _parkingApi.getAvailableParkingSpots(
        position.latitude,
        position.longitude,
      );

      setState(() {
        _parkingSpots = spots;
        _isLoading = false;
      });
    } catch (e) {
      setState(() {
        _isLoading = false;
      });

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('获取停车位信息失败: $e')),
      );
    }
  }

  /// 根据搜索和筛选条件过滤停车位
  List<ParkingSpot> _filterParkingSpots() {
    if (_searchQuery.isEmpty && _selectedRegion == '全部区域') {
      return _parkingSpots;
    }

    return _parkingSpots.where((spot) {
      bool matchesSearch = spot.name.toLowerCase().contains(_searchQuery.toLowerCase()) ||
          spot.region.toLowerCase().contains(_searchQuery.toLowerCase());

      bool matchesRegion = _selectedRegion == '全部区域' || spot.region == _selectedRegion;

      return matchesSearch && matchesRegion;
    }).toList();
  }

  @override
  Widget build(BuildContext context) {
    final themeProvider = Provider.of<ThemeProvider>(context);
    final authProvider = Provider.of<AuthProvider>(context);
    final filteredSpots = _filterParkingSpots();

    return Scaffold(
      appBar: AppBar(
        title: const Text('智能停车助手'),
        actions: [
          // 主题切换按钮
          IconButton(
            icon: Icon(
              themeProvider.isDarkMode ? Icons.light_mode : Icons.dark_mode,
            ),
            onPressed: () {
              themeProvider.toggleTheme();
            },
          ),

          // 个人资料按钮
          IconButton(
            icon: const Icon(Icons.person),
            onPressed: () {
              Navigator.pushNamed(context, '/profile');
            },
          ),
        ],
      ),

      body: Column(
        children: [
          // 搜索和筛选栏
          Padding(
            padding: const EdgeInsets.all(8.0),
            child: Column(
              children: [
                TextField(
                  decoration: InputDecoration(
                    hintText: '搜索停车位...',
                    prefixIcon: const Icon(Icons.search),
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(10),
                    ),
                  ),
                  onChanged: (value) {
                    setState(() {
                      _searchQuery = value;
                    });
                  },
                ),

                const SizedBox(height: 8),

                // 区域筛选下拉菜单
                DropdownButtonFormField<String>(
                  value: _selectedRegion,
                  items: _regions.map((region) {
                    return DropdownMenuItem(
                      value: region,
                      child: Text(region),
                    );
                  }).toList(),
                  onChanged: (value) {
                    setState(() {
                      if (value != null) {
                        _selectedRegion = value;
                      }
                    });
                  },
                  decoration: InputDecoration(
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(10),
                    ),
                    labelText: '选择区域',
                  ),
                ),
              ],
            ),
          ),

          // 停车位列表
          Expanded(
            child: _isLoading
                ? const Center(child: CircularProgressIndicator())
                : filteredSpots.isEmpty
                    ? const Center(child: Text('未找到停车位'))
                    : ListView.builder(
                        itemCount: filteredSpots.length,
                        itemBuilder: (context, index) {
                          ParkingSpot spot = filteredSpots[index];
                          return Card(
                            elevation: 2,
                            margin: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
                            shape: RoundedRectangleBorder(
                              borderRadius: BorderRadius.circular(10),
                            ),
                            child: InkWell(
                              onTap: () {
                                Navigator.push(
                                  context,
                                  MaterialPageRoute(
                                    builder: (context) => ParkingDetailPage(spot: spot),
                                  ),
                                );
                              },
                              child: Padding(
                                padding: const EdgeInsets.all(10),
                                child: Row(
                                  children: [
                                    // 停车位图片
                                    spot.imageUrl.isNotEmpty
                                        ? ClipRRect(
                                            borderRadius: BorderRadius.circular(8),
                                            child: Image.network(
                                              spot.imageUrl,
                                              width: 100,
                                              height: 100,
                                              fit: BoxFit.cover,
                                              errorBuilder: (context, error, stackTrace) {
                                                return const Icon(Icons.parking, size: 100);
                                              },
                                            ),
                                          )
                                        : const Icon(Icons.parking, size: 100),

                                    const SizedBox(width: 10),

                                    // 停车位信息
                                    Expanded(
                                      child: Column(
                                        crossAxisAlignment: CrossAxisAlignment.start,
                                        children:
                                        [
                                          Text(
                                            spot.name,
                                            style: const TextStyle(
                                              fontSize: 18,
                                              fontWeight: FontWeight.bold,
                                            ),
                                          ),

                                          const SizedBox(height: 5),

                                          Row(
                                            children:
                                            [
                                              const Icon(Icons.location_on, size: 16),
                                              const SizedBox(width: 5),
                                              Text('${spot.region} · ${spot.distance}米'),
                                            ],
                                          ),

                                          const SizedBox(height: 5),

                                          Row(
                                            children:
                                            [
                                              const Icon(Icons.local_parking, size: 16),
                                              const SizedBox(width: 5),
                                              Text(spot.spotType),
                                            ],
                                          ),

                                          const SizedBox(height: 5),

                                          Row(
                                            children:
                                            [
                                              const Icon(Icons.monetization_on, size: 16),
                                              const SizedBox(width: 5),
                                              Text('${spot.pricePerHour}元/小时'),
                                            ],
                                          ),
                                        ],
                                      ),
                                    ),

                                    // 停车位状态
                                    Column(
                                      children:
                                      [
                                        Icon(
                                          spot.isOccupied ? Icons.cancel : Icons.check,
                                          color: spot.isOccupied ? Colors.red : Colors.green,
                                          size: 24,
                                        ),
                                        Text(
                                          spot.isOccupied ? '已占用' : '可用',
                                          style: TextStyle(
                                            color: spot.isOccupied ? Colors.red : Colors.green,
                                          ),
                                        ),
                                      ],
                                    ),
                                  ],
                                ),
                              ),
                            ),
                          );
                        },
                      ),
          ),

          // 底部操作栏
          BottomAppBar(
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceAround,
              children:
              [
                IconButton(
                  icon: const Icon(Icons.refresh),
                  onPressed: _loadNearbyParkingSpots,
                  tooltip: '刷新',
                ),

                IconButton(
                  icon: const Icon(Icons.add_location_alt),
                  onPressed: () {
                    // 启动检测功能
                    Navigator.pushNamed(context, '/detection');
                  },
                  tooltip: '检测停车位',
                ),

                IconButton(
                  icon: const Icon(Icons.favorite),
                  onPressed: () {
                    Navigator.pushNamed(context, '/favorites');
                  },
                  tooltip: '我的收藏',
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}