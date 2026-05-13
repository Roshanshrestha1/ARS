import 'package:dio/dio.dart';
import '../../models/user_model.dart';

class AuthApi {
  final Dio dio;
  AuthApi(this.dio);

  /// POST /auth/register
  Future<Map<String, dynamic>> register({
    required String email,
    required String password,
    required String username,
    String? displayName,
  }) async {
    final res = await dio.post(
      '/auth/register',
      data: {
        'email': email,
        'password': password,
        'username': username,
        if (displayName != null) 'display_name': displayName,
      },
    );
    return res.data as Map<String, dynamic>;
  }

  /// POST /auth/login
  Future<Map<String, dynamic>> login({
    required String email,
    required String password,
  }) async {
    final res = await dio.post(
      '/auth/login',
      data: {'email': email, 'password': password},
    );
    return res.data as Map<String, dynamic>;
  }

  /// POST /auth/refresh
  Future<Map<String, dynamic>> refreshToken({required String refreshToken}) async {
    final res = await dio.post(
      '/auth/refresh',
      options: Options(
        headers: {'Authorization': 'Bearer $refreshToken'},
      ),
    );
    return res.data as Map<String, dynamic>;
  }

  /// POST /auth/logout
  Future<void> logout() async {
    try {
      await dio.post('/auth/logout');
    } catch (_) {}
  }

  /// GET /auth/me
  Future<UserModel> getMe() async {
    final res = await dio.get('/auth/me');
    final data = res.data as Map<String, dynamic>;
    return UserModel.fromJson(data['data'] as Map<String, dynamic>? ?? data);
  }

  /// POST /auth/forgot-password
  Future<void> forgotPassword(String email) async {
    await dio.post('/auth/forgot-password', data: {'email': email});
  }

  /// POST /auth/reset-password
  Future<void> resetPassword({
    required String token,
    required String newPassword,
  }) async {
    await dio.post(
      '/auth/reset-password',
      data: {'token': token, 'new_password': newPassword},
    );
  }

  /// GET /auth/check-username?username=
  Future<bool> checkUsername(String username) async {
    final res = await dio.get(
      '/auth/check-username',
      queryParameters: {'username': username},
    );
    final data = res.data as Map<String, dynamic>;
    return data['available'] as bool? ?? false;
  }

  /// POST /auth/setup-username
  Future<Map<String, dynamic>> setupUsername(String username) async {
    final res = await dio.post(
      '/auth/setup-username',
      data: {'username': username},
    );
    return res.data as Map<String, dynamic>;
  }

  /// POST /auth/google
  Future<Map<String, dynamic>> googleAuth(String idToken) async {
    final res = await dio.post('/auth/google', data: {'id_token': idToken});
    return res.data as Map<String, dynamic>;
  }
}
