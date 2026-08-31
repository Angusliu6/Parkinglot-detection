import 'dart:io';
import 'package:image/image.dart' as img;

// 为Web平台提供条件导入
import 'package:flutter/foundation.dart' show kIsWeb;

/// 停车场检测服务类，使用YOLO模型进行停车位检测
class ParkingDetectionService {
  // Web平台不支持Interpreter，所以使用dynamic类型
  dynamic _interpreter;
  final int _inputWidth = 640;
  final int _inputHeight = 640;
  final List<String> _labels = ['empty', 'occupied'];

  /// 加载YOLO模型
  Future<void> loadModel() async {
    try {
      if (kIsWeb) {
        // Web平台不支持直接加载TFLite模型
        // 这里可以实现一个模拟的模型加载，或者连接到服务器进行推理
        print('Web平台: 模型加载模拟成功');
      } else {
        // 非Web平台，尝试导入tflite_flutter包
        try {
          // 使用动态导入以避免编译错误
          final interpreter = await Function('''
            import 'package:tflite_flutter/tflite_flutter.dart';
            Future<dynamic> loadInterpreter() async {
              return await Interpreter.fromAsset('assets/yolov5s.tflite');
            }
          ''')().loadInterpreter();
          _interpreter = interpreter;
          print('模型加载成功');
        } catch (e) {
          print('模型加载失败: $e');
          throw Exception('无法加载检测模型，请确保模型文件存在');
        }
      }
    } catch (e) {
      print('模型加载失败: $e');
      throw Exception('无法加载检测模型，请确保模型文件存在');
    }
  }

  /// 预处理图像
  List<List<List<List<double>>>> _preprocessImage(File imageFile) {
    // 读取图像文件
    img.Image? image = img.decodeImage(imageFile.readAsBytesSync());
    if (image == null) {
      throw Exception('无法加载图像');
    }

    // 调整图像尺寸
    image = img.copyResize(image, width: _inputWidth, height: _inputHeight);

    // 归一化像素值并转换为模型输入格式
    List<List<List<List<double>>>> input = List.generate(
      1, // 批次大小
      (i) => List.generate(
        _inputHeight, // 高度
        (j) => List.generate(
          _inputWidth, // 宽度
          (k) => [
            image.getPixel(k, j).r / 255.0, // R通道
            image.getPixel(k, j).g / 255.0, // G通道
            image.getPixel(k, j).b / 255.0, // B通道
          ],
        ),
      ),
    );

    return input;
  }

  /// 执行检测
  Future<List<Map<String, dynamic>>> detectParkingSpots(File imageFile) async {
    if (_interpreter == null) {
      await loadModel();
    }

    // 预处理图像
    final input = _preprocessImage(imageFile);

    // 准备输出张量
    // 注意：这里的输出形状需要根据实际使用的YOLO模型进行调整
    final outputShapes = _interpreter!.getOutputTensor(0).shape;
    final outputType = _interpreter!.getOutputTensor(0).type;
    final output = List.generate(
      outputShapes[0],
      (i) => List.generate(
        outputShapes[1],
        (j) => List.filled(outputShapes[2], 0.0),
      ),
    );

    // 运行模型
    _interpreter!.run(input, output);

    // 解析输出
    return _parseOutput(output);
  }

  /// 解析模型输出
  List<Map<String, dynamic>> _parseOutput(List<List<List<double>>> output) {
    List<Map<String, dynamic>> results = [];

    // 遍历所有检测结果
    for (var i = 0; i < output.length; i++) {
      for (var j = 0; j < output[i].length; j++) {
        // 跳过置信度低的检测
        if (output[i][j][4] < 0.5) continue;

        // 获取类别概率
        double maxProb = 0;
        int classId = 0;
        for (var k = 5; k < output[i][j].length; k++) {
          if (output[i][j][k] > maxProb) {
            maxProb = output[i][j][k];
            classId = k - 5;
          }
        }

        // 只保留停车位类别
        if (classId >= 0 && classId < _labels.length) {
          // 计算边界框坐标
          double x = output[i][j][0];
          double y = output[i][j][1];
          double w = output[i][j][2];
          double h = output[i][j][3];

          // 转换为图像坐标系
          double left = (x - w / 2) / _inputWidth;
          double top = (y - h / 2) / _inputHeight;
          double right = (x + w / 2) / _inputWidth;
          double bottom = (y + h / 2) / _inputHeight;

          results.add({
            'class': _labels[classId],
            'confidence': maxProb,
            'box': [left, top, right, bottom],
          });
        }
      }
    }

    return results;
  }

  /// 释放模型资源
  void dispose() {
    _interpreter?.close();
  }
}