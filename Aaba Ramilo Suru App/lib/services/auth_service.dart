import 'package:flutter/foundation.dart';

import '../models/user_model.dart';
import './api_service.dart';

class AuthService extends ChangeNotifier {
  static final AuthService _instance = AuthService._internal();
  factory AuthService() => _instance;
  AuthService._internal();

  UserModel? _currentUser;
  bool _isLoading = false;
  String? _error;

  UserModel? get currentUser => _currentUser;
  bool get isLoggedIn =>
      _currentUser != null && ApiService.instance.isAuthenticated;
  bool get isLoading => _isLoading;
  String? get error => _error;

  Future<void> initialize() async {
    await ApiService.instance.loadTokens();
    if (ApiService.instance.isAuthenticated) {
      try {
        _currentUser = await ApiService.instance.getMe();
        notifyListeners();
      } catch (_) {
        await ApiService.instance.clearTokens();
      }
    }
  }

  Future<bool> login({required String email, required String password}) async {
    _isLoading = true;
    _error = null;
    notifyListeners();
    try {
      final data = await ApiService.instance.login(
        email: email,
        password: password,
      );

      // Handle various response formats:
      // Format 1: data['token'], data['user']
      // Format 2: data['data']['access_token'], data['data']['admin']
      // Format 3: data['data']['access_token'], data['data']['user']

      String? token;
      String? refreshToken;
      Map<String, dynamic>? userData;

      // Try Format 1 first (standard)
      token = data['token'] as String?;
      refreshToken = data['refreshToken'] as String?;
      userData = data['user'] as Map<String, dynamic>?;

      // If not found, try Format 2 (admin format)
      if (token == null && data['data'] != null) {
        final dataSection = data['data'] as Map<String, dynamic>;
        token = dataSection['access_token'] as String?;
        refreshToken = dataSection['refresh_token'] as String?;

        // User data could be in 'admin' or 'user' field
        userData =
            dataSection['admin'] as Map<String, dynamic>? ??
            dataSection['user'] as Map<String, dynamic>?;
      }

      // If still not found, try top-level 'data' as user data
      if (userData == null) {
        userData = data['data'] as Map<String, dynamic>?;
      }

      if (token == null) {
        throw Exception('No token in response');
      }

      if (userData == null) {
        throw Exception('No user data in response');
      }

      await ApiService.instance.saveTokens(token, refreshToken);
      _currentUser = UserModel.fromJson(userData);
      _isLoading = false;
      notifyListeners();
      return true;
    } catch (e) {
      _error = _parseError(e);
      _isLoading = false;
      notifyListeners();
      return false;
    }
  }

  Future<bool> register({
    required String email,
    required String password,
    required String username,
    String? displayName,
  }) async {
    _isLoading = true;
    _error = null;
    notifyListeners();
    try {
      final data = await ApiService.instance.register(
        email: email,
        password: password,
        username: username,
        displayName: displayName,
      );

      // Handle response format: token and refreshToken at top level, user data in 'data' or 'user' field
      final token = data['token'] as String?;
      final refreshToken = data['refreshToken'] as String?;

      // User data might be in 'data' field (our format) or 'user' field (alternative format)
      final userData =
          data['data'] as Map<String, dynamic>? ??
          data['user'] as Map<String, dynamic>? ??
          data as Map<String, dynamic>;

      if (token == null) {
        throw Exception('No token in response');
      }

      await ApiService.instance.saveTokens(token, refreshToken);
      _currentUser = UserModel.fromJson(userData);
      _isLoading = false;
      notifyListeners();
      return true;
    } catch (e) {
      _error = _parseError(e);
      _isLoading = false;
      notifyListeners();
      return false;
    }
  }

  Future<bool> googleSignIn(String idToken) async {
    _isLoading = true;
    _error = null;
    notifyListeners();
    try {
      final data = await ApiService.instance.googleAuth(idToken);
      await ApiService.instance.saveTokens(
        data['token'] as String,
        data['refreshToken'] as String?,
      );
      _currentUser = UserModel.fromJson(data['user'] as Map<String, dynamic>);
      _isLoading = false;
      notifyListeners();
      return true;
    } catch (e) {
      _error = _parseError(e);
      _isLoading = false;
      notifyListeners();
      return false;
    }
  }

  Future<void> logout() async {
    await ApiService.instance.logout();
    _currentUser = null;
    notifyListeners();
  }

  Future<bool> setupUsername(String username) async {
    _isLoading = true;
    _error = null;
    notifyListeners();
    try {
      await ApiService.instance.setupUsername(username);
      if (_currentUser != null) {
        _currentUser = _currentUser!.copyWith(username: username);
      }
      _isLoading = false;
      notifyListeners();
      return true;
    } catch (e) {
      _error = _parseError(e);
      _isLoading = false;
      notifyListeners();
      return false;
    }
  }

  Future<bool> updateProfile(Map<String, dynamic> data) async {
    _isLoading = true;
    _error = null;
    notifyListeners();
    try {
      final updated = await ApiService.instance.updateProfile(data);
      _currentUser = updated;
      _isLoading = false;
      notifyListeners();
      return true;
    } catch (e) {
      _error = _parseError(e);
      _isLoading = false;
      notifyListeners();
      return false;
    }
  }

  void clearError() {
    _error = null;
    notifyListeners();
  }

  String _parseError(dynamic e) {
    if (e is Exception) {
      final msg = e.toString();
      if (msg.contains('401')) return 'Invalid email or password';
      if (msg.contains('409')) return 'Email or username already exists';
      if (msg.contains('network') || msg.contains('SocketException')) {
        return 'No internet connection';
      }
      return 'Something went wrong. Please try again.';
    }
    return 'Something went wrong. Please try again.';
  }
}
