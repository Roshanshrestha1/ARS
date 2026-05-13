import 'package:flutter/foundation.dart';

/// Mock auth state — single source of truth for logged-in user data.
/// In production, replace with ARS backend/real auth.
class MockAuthService extends ChangeNotifier {
  static final MockAuthService _instance = MockAuthService._internal();
  factory MockAuthService() => _instance;
  MockAuthService._internal();

  bool _isLoggedIn = false;
  Map<String, dynamic> _user = {};

  bool get isLoggedIn => _isLoggedIn;
  Map<String, dynamic> get user => _user;

  String get displayName => _user['displayName'] as String? ?? 'Guest';
  String get username => _user['username'] as String? ?? '@guest';
  String get email => _user['email'] as String? ?? '';
  String get avatarUrl => _user['avatarUrl'] as String? ?? '';

  void login({
    String displayName = 'Roshan Shrestha',
    String username = '@roshan_britisharmy',
    String email = 'admin@gmail.com',
    String avatarUrl =
        'https://img.rocket.new/generatedImages/rocket_gen_img_1286f535b-1763301434138.png',
  }) {
    _isLoggedIn = true;
    _user = {
      'displayName': displayName,
      'username': username,
      'email': email,
      'avatarUrl': avatarUrl,
    };
    notifyListeners();
  }

  void logout() {
    _isLoggedIn = false;
    _user = {};
    notifyListeners();
  }
}
