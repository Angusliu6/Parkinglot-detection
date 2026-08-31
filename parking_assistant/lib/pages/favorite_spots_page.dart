import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../api/parking_api.dart';
import '../models/parking_spot.dart';
import '../providers/auth_provider.dart';
import 'parking_detail_page.dart';

/// 收藏停车位页面组件
class FavoriteSpotsPage extends StatefulWidget {
  const FavoriteSpotsPage({super.key});

  @override
  State<FavoriteSpotsPage> createState() => _FavoriteSpotsPageState();
}

class _FavoriteSpotsPageState extends State<FavoriteSpotsPage> {
  final ParkingApi _parkingApi = ParkingApi();
  List<ParkingSpot> _favoriteSpots = [];
  bool _isLoading = false;

  @override
  void initState() {
    super.initState();
    _loadFavoriteSpots();
  }

  /// 加载收藏的停车位
  Future<void> _loadFavoriteSpots() async {
    setState(() {
      _isLoading = true;
    });

    try {
      List<ParkingSpot> spots = await _parkingApi.getUserFavoriteSpots();

      setState(() {
        _favoriteSpots = spots;
        _isLoading = false;
      });
    } catch (e) {
      setState(() {
        _isLoading = false;
      });

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('获取收藏停车位失败: $e')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('我的收藏'),
      ),

      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : _favoriteSpots.isEmpty
              ? const Center(child: Text('您还没有收藏任何停车位'))
              : ListView.builder(
                  itemCount: _favoriteSpots.length,
                  itemBuilder: (context, index) {
                    ParkingSpot spot = _favoriteSpots[index];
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
                          ).then((value) {
                            // 从详情页返回时刷新列表
                            _loadFavoriteSpots();
                          });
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
    );
  }
}