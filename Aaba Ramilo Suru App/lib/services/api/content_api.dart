import 'package:dio/dio.dart';
import '../../models/video_model.dart';
import '../../models/notification_model.dart';

class ContentApi {
  final Dio dio;
  ContentApi(this.dio);

  // ─── Hashtags ─────────────────────────────────────────────────────────────

  Future<List<Map<String, dynamic>>> getTrendingHashtags() async {
    final res = await dio.get('/hashtags/trending');
    final body = res.data as Map<String, dynamic>;
    final list =
        (body['data'] as List<dynamic>?) ??
        (body['hashtags'] as List<dynamic>?) ??
        [];
    return list.map((h) => h as Map<String, dynamic>).toList();
  }

  Future<Map<String, dynamic>> getHashtagDetails(String tag) async {
    final res = await dio.get('/hashtags/$tag');
    return res.data as Map<String, dynamic>;
  }

  Future<List<VideoModel>> getHashtagVideos(String tag, {int page = 1}) async {
    final res = await dio.get(
      '/hashtags/$tag/videos',
      queryParameters: {'page': page},
    );
    final body = res.data as Map<String, dynamic>;
    final list =
        (body['data'] as List<dynamic>?) ??
        (body['videos'] as List<dynamic>?) ??
        [];
    return list
        .map((v) => VideoModel.fromJson(v as Map<String, dynamic>))
        .toList();
  }

  Future<List<Map<String, dynamic>>> searchHashtags(String query) async {
    final res = await dio.get(
      '/hashtags/search',
      queryParameters: {'q': query},
    );
    final body = res.data as Map<String, dynamic>;
    final list =
        (body['data'] as List<dynamic>?) ??
        (body['hashtags'] as List<dynamic>?) ??
        [];
    return list.map((h) => h as Map<String, dynamic>).toList();
  }

  // ─── Sounds ───────────────────────────────────────────────────────────────

  Future<List<Map<String, dynamic>>> getTrendingSounds() async {
    final res = await dio.get('/sounds/trending');
    final body = res.data as Map<String, dynamic>;
    final list =
        (body['data'] as List<dynamic>?) ??
        (body['sounds'] as List<dynamic>?) ??
        [];
    return list.map((s) => s as Map<String, dynamic>).toList();
  }

  Future<Map<String, dynamic>> getSoundDetails(String soundId) async {
    final res = await dio.get('/sounds/$soundId');
    return res.data as Map<String, dynamic>;
  }

  Future<List<VideoModel>> getSoundVideos(
    String soundId, {
    int page = 1,
  }) async {
    final res = await dio.get(
      '/sounds/$soundId/videos',
      queryParameters: {'page': page},
    );
    final body = res.data as Map<String, dynamic>;
    final list =
        (body['data'] as List<dynamic>?) ??
        (body['videos'] as List<dynamic>?) ??
        [];
    return list
        .map((v) => VideoModel.fromJson(v as Map<String, dynamic>))
        .toList();
  }

  Future<List<Map<String, dynamic>>> searchSounds(String query) async {
    final res = await dio.get(
      '/sounds/search',
      queryParameters: {'q': query},
    );
    final body = res.data as Map<String, dynamic>;
    final list =
        (body['data'] as List<dynamic>?) ??
        (body['sounds'] as List<dynamic>?) ??
        [];
    return list.map((s) => s as Map<String, dynamic>).toList();
  }

  Future<List<Map<String, dynamic>>> getSounds({
    String? search,
    String? category,
  }) async {
    final res = await dio.get(
      '/sounds',
      queryParameters: {
        if (search != null) 'search': search,
        if (category != null) 'category': category,
      },
    );
    final body = res.data as Map<String, dynamic>;
    final list =
        (body['data'] as List<dynamic>?) ??
        (body['sounds'] as List<dynamic>?) ??
        [];
    return list.map((s) => s as Map<String, dynamic>).toList();
  }

  // ─── Search ───────────────────────────────────────────────────────────────

  Future<Map<String, dynamic>> searchAll(String query) async {
    final res = await dio.get('/search/all', queryParameters: {'q': query});
    return res.data as Map<String, dynamic>;
  }

  Future<List<VideoModel>> searchVideos(String query, {int page = 1}) async {
    final res = await dio.get(
      '/search/videos',
      queryParameters: {'q': query, 'page': page},
    );
    final body = res.data as Map<String, dynamic>;
    final list =
        (body['data'] as List<dynamic>?) ??
        (body['videos'] as List<dynamic>?) ??
        [];
    return list
        .map((v) => VideoModel.fromJson(v as Map<String, dynamic>))
        .toList();
  }

  Future<Map<String, dynamic>> search(
    String query, {
    String type = 'all',
    int page = 1,
  }) async {
    final res = await dio.get(
      '/search/all',
      queryParameters: {'q': query, 'page': page},
    );
    return res.data as Map<String, dynamic>;
  }

  // ─── Notifications ────────────────────────────────────────────────────────

  Future<List<NotificationModel>> getNotifications({int page = 1}) async {
    final res = await dio.get(
      '/notifications',
      queryParameters: {'page': page},
    );
    final body = res.data as Map<String, dynamic>;
    final list =
        (body['data'] as List<dynamic>?) ??
        (body['notifications'] as List<dynamic>?) ??
        [];
    return list
        .map((n) => NotificationModel.fromJson(n as Map<String, dynamic>))
        .toList();
  }

  Future<void> markNotificationRead(String id) async {
    await dio.post('/notifications/$id/read');
  }

  Future<void> markAllNotificationsRead() async {
    await dio.post('/notifications/read-all');
  }

  Future<int> getUnreadNotificationCount() async {
    final res = await dio.get('/notifications/unread-count');
    final body = res.data as Map<String, dynamic>;
    return (body['data'] as Map<String, dynamic>?)?['count'] as int? ??
        body['count'] as int? ??
        0;
  }

  // ─── Discover & Analytics ─────────────────────────────────────────────────

  Future<Map<String, dynamic>> getDiscover() async {
    final res = await dio.get('/discover');
    return res.data as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> getVideoAnalytics() async {
    final res = await dio.get('/analytics/videos');
    return res.data as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> getProfileAnalytics() async {
    final res = await dio.get('/analytics/profile');
    return res.data as Map<String, dynamic>;
  }

  // ─── Settings ─────────────────────────────────────────────────────────────

  Future<Map<String, dynamic>> getSettings() async {
    final res = await dio.get('/settings');
    return res.data as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> updatePrivacySettings({
    required bool isPrivate,
  }) async {
    final res = await dio.put(
      '/settings/privacy',
      data: {'is_private': isPrivate},
    );
    return res.data as Map<String, dynamic>;
  }

  // ─── Reports ──────────────────────────────────────────────────────────────

  Future<void> reportContent({
    required String type,
    required String targetId,
    required String reason,
    String? description,
  }) async {
    await dio.post(
      '/reports',
      data: {
        'type': type,
        'target_id': targetId,
        'reason': reason,
        if (description != null) 'description': description,
      },
    );
  }
}
