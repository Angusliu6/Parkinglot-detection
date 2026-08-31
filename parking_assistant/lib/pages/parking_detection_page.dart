import 'dart:io';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import '../services/parking_detection_service.dart';

/// 停车位检测页面组件
class ParkingDetectionPage extends StatefulWidget {
  const ParkingDetectionPage({super.key});

  @override
  State<ParkingDetectionPage> createState() => _ParkingDetectionPageState();
}

class _ParkingDetectionPageState extends State<ParkingDetectionPage> {
  final ParkingDetectionService _detectionService = ParkingDetectionService();
  final ImagePicker _imagePicker = ImagePicker();
  File? _selectedImage;
  List<Map<String, dynamic>> _detectionResults = [];
  bool _isDetecting = false;
  bool _isModelLoaded = false;

  @override
  void initState() {
    super.initState();
    _loadModel();
  }

  @override
  void dispose() {
    _detectionService.dispose();
    super.dispose();
  }

  /// 加载检测模型
  Future<void> _loadModel() async {
    try {
      await _detectionService.loadModel();
      setState(() {
        _isModelLoaded = true;
      });
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('模型加载失败: $e')),
      );
    }
  }

  /// 从相机获取图像
  Future<void> _pickImageFromCamera() async {
    final XFile? image = await _imagePicker.pickImage(source: ImageSource.camera);
    if (image != null) {
      setState(() {
        _selectedImage = File(image.path);
        _detectionResults = [];
      });
    }
  }

  /// 从相册获取图像
  Future<void> _pickImageFromGallery() async {
    final XFile? image = await _imagePicker.pickImage(source: ImageSource.gallery);
    if (image != null) {
      setState(() {
        _selectedImage = File(image.path);
        _detectionResults = [];
      });
    }
  }

  /// 执行停车位检测
  Future<void> _detectParkingSpots() async {
    if (_selectedImage == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('请先选择一张图片')),
      );
      return;
    }

    if (!_isModelLoaded) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('模型尚未加载完成，请稍候')),
      );
      return;
    }

    setState(() {
      _isDetecting = true;
    });

    try {
      List<Map<String, dynamic>> results = await _detectionService.detectParkingSpots(
        _selectedImage!,
      );

      setState(() {
        _detectionResults = results;
        _isDetecting = false;
      });

      // 显示检测结果统计
      int emptySpots = results.where((result) => result['class'] == 'empty').length;
      int occupiedSpots = results.where((result) => result['class'] == 'occupied').length;

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('检测完成：$emptySpots个空位，$occupiedSpots个已占用')),
      );
    } catch (e) {
      setState(() {
        _isDetecting = false;
      });

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('检测失败: $e')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('停车位检测'),
      ),

      body: SingleChildScrollView(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // 图像显示区域
            Container(
              height: 400,
              color: Colors.grey[200],
              child: _selectedImage != null
                  ? Image.file(
                      _selectedImage!,
                      fit: BoxFit.contain,
                    )
                  : const Center(
                      child: Text('请选择或拍摄一张包含停车位的图片'),
                    ),
            ),

            // 操作按钮
            Padding(
              padding: const EdgeInsets.all(16.0),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.spaceAround,
                children:
                [
                  ElevatedButton.icon(
                    onPressed: _pickImageFromCamera,
                    icon: const Icon(Icons.camera_alt),
                    label: const Text('拍摄照片'),
                    style: ElevatedButton.styleFrom(
                      padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(10),
                      ),
                    ),
                  ),

                  ElevatedButton.icon(
                    onPressed: _pickImageFromGallery,
                    icon: const Icon(Icons.photo_library),
                    label: const Text('从相册选择'),
                    style: ElevatedButton.styleFrom(
                      padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(10),
                      ),
                    ),
                  ),
                ],
              ),
            ),

            // 检测按钮
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16.0),
              child: ElevatedButton(
                onPressed: (_isDetecting || _selectedImage == null) ? null : _detectParkingSpots,
                style: ElevatedButton.styleFrom(
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(10),
                  ),
                  textStyle: const TextStyle(fontSize: 18),
                ),
                child: _isDetecting
                    ? const CircularProgressIndicator(color: Colors.white)
                    : const Text('开始检测'),
              ),
            ),

            const SizedBox(height: 20),

            // 检测结果
            if (_detectionResults.isNotEmpty)
              Padding(
                padding: const EdgeInsets.all(16.0),
                child:
                Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children:
                  [
                    const Text(
                      '检测结果:',
                      style: TextStyle(
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                      ),
                    ),

                    const SizedBox(height: 10),

                    ListView.builder(
                      shrinkWrap: true,
                      physics: const NeverScrollableScrollPhysics(),
                      itemCount: _detectionResults.length,
                      itemBuilder: (context, index) {
                        Map<String, dynamic> result = _detectionResults[index];
                        return Card(
                          margin: const EdgeInsets.symmetric(vertical: 5),
                          child: Padding(
                            padding: const EdgeInsets.all(10),
                            child: Row(
                              mainAxisAlignment: MainAxisAlignment.spaceBetween,
                              children:
                              [
                                Text(
                                  '停车位 ${index + 1}: ${result['class']}',
                                  style: TextStyle(
                                    color: result['class'] == 'empty' ? Colors.green : Colors.red,
                                  ),
                                ),
                                Text('置信度: ${(result['confidence'] * 100).toStringAsFixed(1)}%'),
                              ],
                            ),
                          ),
                        );
                      },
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