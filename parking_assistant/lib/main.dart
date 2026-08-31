import 'package:flutter/material.dart';
import 'package:parking_assistant/providers/theme_provider.dart';
import 'package:parking_assistant/providers/auth_provider.dart';
import 'package:parking_assistant/providers/bottom_navigation_provider.dart';
import 'package:parking_assistant/widgets/bottom_navigation_bar.dart';
import 'package:provider/provider.dart';
import 'package:get_it/get_it.dart';
import 'package:parking_assistant/api/parking_api.dart';
import 'package:parking_assistant/services/location_service.dart';
import 'package:parking_assistant/services/mock_location_service.dart';
import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:parking_assistant/services/storage_service.dart';
import 'app_routes.dart';

void main() {
  // 初始化服务定位器
  setupGetIt();

  runApp(
    MultiProvider(
      providers: [
        ChangeNotifierProvider(create: (context) => ThemeProvider()),
        ChangeNotifierProvider(create: (context) => AuthProvider()),
        ChangeNotifierProvider(create: (context) => BottomNavigationProvider()),
      ],
      child: const MyApp(),
    ),
  );
}

void setupGetIt() {
  // 注册服务
  GetIt.instance.registerSingleton<ParkingApi>(ParkingApi());
  
  // 根据平台注册不同的LocationService实现
  if (kIsWeb) {
    GetIt.instance.registerSingleton<LocationService>(MockLocationService());
  } else {
    GetIt.instance.registerSingleton<LocationService>(LocationService());
  }
  
  GetIt.instance.registerSingleton<StorageService>(StorageService());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return Consumer<ThemeProvider>(
      builder: (context, themeProvider, child) {
        return MaterialApp(
          title: '智能停车助手',
          theme: themeProvider.isDarkMode
              ? ThemeData.dark().copyWith(
                  primaryColor: Colors.blue,
                  colorScheme: ColorScheme.dark(
                    primary: Colors.blue,
                    secondary: Colors.blueAccent,
                  ),
                )
              : ThemeData.light().copyWith(
                  primaryColor: Colors.blue,
                  colorScheme: ColorScheme.light(
                    primary: Colors.blue,
                    secondary: Colors.blueAccent,
                  ),
                ),
          home: const BottomNavigationBarWidget(),
          onGenerateRoute: AppRoutes.generateRoute,
          debugShowCheckedModeBanner: false,
        );
      },
    );
  }
}