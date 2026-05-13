import 'package:flutter/material.dart';

import '../presentation/splash_screen/splash_screen.dart';
import '../presentation/upload_screen/upload_screen.dart';
import '../presentation/auth/login_screen.dart';
import '../presentation/auth/register_screen.dart';
import '../presentation/auth/username_setup_screen.dart';
import '../presentation/auth/forgot_password_screen.dart';
import '../presentation/coins_screen/coins_screen.dart';
import '../widgets/app_shell.dart';

class AppRoutes {
  static const String initial = '/';
  static const String splashScreen = '/splash-screen';
  static const String appShell = '/app-shell';
  static const String uploadScreen = '/upload-screen';
  static const String loginScreen = '/login';
  static const String registerScreen = '/register';
  static const String usernameSetup = '/username-setup';
  static const String forgotPassword = '/forgot-password';
  static const String editProfile = '/edit-profile';
  static const String coinsScreen = '/coins';

  // Legacy routes kept for compatibility
  static const String profileScreen = '/profile-screen';
  static const String discoverScreen = '/discover-screen';
  static const String feedScreen = '/feed-screen';

  static Map<String, WidgetBuilder> routes = {
    initial: (context) => const SplashScreen(),
    splashScreen: (context) => const SplashScreen(),
    appShell: (context) => const AppShell(),
    uploadScreen: (context) => const UploadScreen(),
    loginScreen: (context) => const LoginScreen(),
    registerScreen: (context) => const RegisterScreen(),
    usernameSetup: (context) => const UsernameSetupScreen(),
    forgotPassword: (context) => const ForgotPasswordScreen(),
    coinsScreen: (context) => const CoinsScreen(),
    // Legacy routes redirect to app shell
    feedScreen: (context) => const AppShell(),
    discoverScreen: (context) => const AppShell(),
    profileScreen: (context) => const AppShell(),
  };
}
