import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:url_launcher/url_launcher.dart';
import '../api/parking_api.dart';
import '../models/parking_spot.dart';
import '../providers/auth_provider.dart';

/// 停车位详情页组件
class ParkingDetailPage extends StatefulWidget {
  final ParkingSpot spot;

  const ParkingDetailPage({super.key, required this.spot});

  @override
  State<ParkingDetailPage> createState() => _ParkingDetailPageState();
}

class _ParkingDetailPageState extends State<ParkingDetailPage> {
  final ParkingApi _parkingApi = ParkingApi();
  bool _isLoading = false;
  bool _isFavorite = false;

  @override
  void initState() {
    super.initState();
    _isFavorite = widget.spot.isFavorite;
  }

  /// 切换收藏状态
  Future<void> _toggleFavorite() async {
    setState(() {
      _isLoading = true;
    });

    try {
      bool result = await _parkingApi.favoriteParkingSpot(widget.spot.id);

      setState(() {
        _isFavorite = result;
        _isLoading = false;
      });

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(result ? '收藏成功' : '取消收藏成功')),
      );
    } catch (e) {
      setState(() {
        _isLoading = false;
      });

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('操作失败: $e')),
      );
    }
  }

  /// 导航到停车位
  void _navigateToParkingSpot() async {
    final Uri googleMapsUrl = Uri.parse(
      'https://www.google.com/maps/search/?api=1&query=${widget.spot.latitude},${widget.spot.longitude}',
    );

    if (await canLaunchUrl(googleMapsUrl)) {
      await launchUrl(googleMapsUrl);
    } else {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('无法打开地图应用')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final authProvider = Provider.of<AuthProvider>(context);

    return Scaffold(
      appBar: AppBar(
        title: const Text('停车位详情'),
        actions: [
          IconButton(
            icon: Icon(
              _isFavorite ? Icons.favorite : Icons.favorite_border,
              color: _isFavorite ? Colors.red : null,
            ),
            onPressed: _isLoading ? null : _toggleFavorite,
          ),
        ],
      ),

      body: SingleChildScrollView(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // 停车位图片
            widget.spot.imageUrl.isNotEmpty
                ? Image.network(
                    widget.spot.imageUrl,
                    height: 250,
                    fit: BoxFit.cover,
                    errorBuilder: (context, error, stackTrace) {
                      return Container(
                        height: 250,
                        color: Colors.grey[200],
                        child: const Icon(Icons.local_parking, size: 100),
                      );
                    },
                  )
                : Container(
                    height: 250,
                    color: Colors.grey[200],
                    child: const Icon(Icons.local_parking, size: 100),
                  ),

            // 停车位基本信息
            Padding(
              padding: const EdgeInsets.all(16.0),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children:
                [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children:
                    [
                      Text(
                        widget.spot.name,
                        style: const TextStyle(
                          fontSize: 24,
                          fontWeight: FontWeight.bold,
                        ),
                      ),

                      Chip(
                        label: Text(widget.spot.isOccupied ? '已占用' : '可用'),
                        color: WidgetStateProperty.all(
                              widget.spot.isOccupied
                                  ? Colors.red.shade100
                                  : Colors.green.shade100),
                        labelStyle: TextStyle(
                          color: widget.spot.isOccupied ? Colors.red : Colors.green,
                        ),
                      ),
                    ],
                  ),

                  const SizedBox(height: 10),

                  // 区域信息
                  Row(
                    children:
                    [
                      const Icon(Icons.location_on, size: 20),
                      const SizedBox(width: 8),
                      Text(
                        widget.spot.region,
                        style: const TextStyle(fontSize: 16),
                      ),
                      const SizedBox(width: 16),
                      const Icon(Icons.social_distance, size: 20),
                      const SizedBox(width: 8),
                      Text(
                        '${widget.spot.distance}米',
                        style: const TextStyle(fontSize: 16),
                      ),
                    ],
                  ),

                  const SizedBox(height: 10),

                  // 车位类型
                  Row(
                    children:
                    [
                      const Icon(Icons.local_parking, size: 20),
                      const SizedBox(width: 8),
                      Text(
                        widget.spot.spotType,
                        style: const TextStyle(fontSize: 16),
                      ),
                      const SizedBox(width: 16),
                      const Icon(Icons.monetization_on, size: 20),
                      const SizedBox(width: 8),
                      Text(
                        '${widget.spot.pricePerHour}元/小时',
                        style: const TextStyle(fontSize: 16),
                      ),
                    ],
                  ),

                  const SizedBox(height: 20),

                  // 详细描述
                  const Text(
                    '详细描述',
                    style: TextStyle(
                      fontSize: 18,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Text(
                    '这是位于${widget.spot.region}的${widget.spot.spotType}，距离您当前位置约${widget.spot.distance}米。该停车位${widget.spot.isOccupied ? '已被占用' : '当前可用'}。',
                    style: const TextStyle(fontSize: 16),
                  ),

                  const SizedBox(height: 20),

                  // 操作按钮
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                    children:
                    [
                      ElevatedButton.icon(
                        onPressed: _navigateToParkingSpot,
                        icon: const Icon(Icons.navigation),
                        label: const Text('导航'),
                        style: ElevatedButton.styleFrom(
                          padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 12),
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(10),
                          ),
                        ),
                      ),

                      ElevatedButton.icon(
                        onPressed: widget.spot.isOccupied
                            ? null
                            : () {
                                // 预订逻辑
                                ScaffoldMessenger.of(context).showSnackBar(
                                  const SnackBar(content: Text('预订功能开发中')),
                                );
                              },
                        icon: const Icon(Icons.book),
                        label: const Text('预订'),
                        style: ElevatedButton.styleFrom(
                          padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 12),
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(10),
                          ),
                          backgroundColor: widget.spot.isOccupied ? Colors.grey : null,
                        ),
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}