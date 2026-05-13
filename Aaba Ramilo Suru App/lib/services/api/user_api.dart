import 'package:dio/dio.dart';
import '../../models/user_model.dart';
import '../../models/video_model.dart';

class UserApi {
  final Dio dio;
  UserApi(this.dio);

  /// GET /api/users?page=&limit=&search=
  Future<Map<String, dynamic>> getUsers({
    int page = 1,
    int limit = 20,
    String? search,
  }) async {
    final res = await dio.get(
      '/users',
      queryParameters: {
        'page': page,
        'limit': limit,
        if (search != null && search.isNotEmpty) 'search': search,
      },
    );
    return res.data as Map<String, dynamic>;
  }

  /// GET /api/users/<user_id>
  Future<UserModel> getUserById(String userId) async {
    final res = await dio.get('/users/$userId');
    final body = res.data as Map<String, dynamic>;
    return UserModel.fromJson(body['data'] as Map<String, dynamic>? ?? body);
  }

  /// PUT /api/users/me
  Future<UserModel> updateProfile(Map<String, dynamic> data) async {
    final res = await dio.put('/users/me', data: data);
    final body = res.data as Map<String, dynamic>;
    return UserModel.fromJson(body['data'] as Map<String, dynamic>? ?? body);
  }

  /// PUT /api/users/me (multipart with image)
  Future<UserModel> updateProfileWithImage({
    required Map<String, dynamic> fields,
    String? imagePath,
  }) async {
    FormData formData;
    if (imagePath != null) {
      formData = FormData.fromMap({
        ...fields,
        'profile_pic': await MultipartFile.fromFile(imagePath),
      });
    } else {
      formData = FormData.fromMap(fields);
    }
    final res = await dio.put('/users/me', data: formData);
    final body = res.data as Map<String, dynamic>;
    return UserModel.fromJson(body['data'] as Map<String, dynamic>? ?? body);
  }

  /// PUT /api/users/me/avatar
  Future<Map<String, dynamic>> updateAvatar(String avatarUrl) async {
    final res = await dio.put(
      '/users/me/avatar',
      data: {'avatar_url': avatarUrl},
    );
    return res.data as Map<String, dynamic>;
  }

  /// PUT /api/users/me/cover
  Future<Map<String, dynamic>> updateCover(String coverUrl) async {
    final res = await dio.put('/users/me/cover', data: {'cover_url': coverUrl});
    return res.data as Map<String, dynamic>;
  }

  /// GET /api/users/<user_id>/videos?page=&limit=
  Future<List<VideoModel>> getUserVideosById(
    String userId, {
    int page = 1,
    int limit = 20,
  }) async {
    final res = await dio.get(
      '/users/$userId/videos',
      queryParameters: {'page': page, 'limit': limit},
    );
    final body = res.data as Map<String, dynamic>;
    final list =
        ((body['data'] as Map<String, dynamic>?)?['videos']
            as List<dynamic>?) ??
        (body['videos'] as List<dynamic>?) ??
        [];
    return list
        .map((v) => VideoModel.fromJson(v as Map<String, dynamic>))
        .toList();
  }

  /// GET /api/users/<user_id>/liked?page=&limit=
  Future<List<VideoModel>> getUserLikedVideos(
    String userId, {
    int page = 1,
    int limit = 20,
  }) async {
    final res = await dio.get(
      '/users/$userId/liked',
      queryParameters: {'page': page, 'limit': limit},
    );
    final body = res.data as Map<String, dynamic>;
    final list =
        ((body['data'] as Map<String, dynamic>?)?['videos']
            as List<dynamic>?) ??
        (body['videos'] as List<dynamic>?) ??
        [];
    return list
        .map((v) => VideoModel.fromJson(v as Map<String, dynamic>))
        .toList();
  }

  /// GET /api/users/<user_id>/saved?page=&limit=
  Future<List<VideoModel>> getUserSavedVideos(
    String userId, {
    int page = 1,
    int limit = 20,
  }) async {
    final res = await dio.get(
      '/users/$userId/saved',
      queryParameters: {'page': page, 'limit': limit},
    );
    final body = res.data as Map<String, dynamic>;
    final list =
        ((body['data'] as Map<String, dynamic>?)?['videos']
            as List<dynamic>?) ??
        (body['videos'] as List<dynamic>?) ??
        [];
    return list
        .map((v) => VideoModel.fromJson(v as Map<String, dynamic>))
        .toList();
  }

  /// GET /api/users/<user_id>/followers?page=&limit=
  Future<List<UserModel>> getFollowers(String userId, {int page = 1}) async {
    final res = await dio.get(
      '/users/$userId/followers',
      queryParameters: {'page': page},
    );
    final body = res.data as Map<String, dynamic>;
    final list =
        (body['data'] as List<dynamic>?) ??
        (body['users'] as List<dynamic>?) ??
        [];
    return list
        .map((u) => UserModel.fromJson(u as Map<String, dynamic>))
        .toList();
  }

  /// GET /api/users/<user_id>/following?page=&limit=
  Future<List<UserModel>> getFollowing(String userId, {int page = 1}) async {
    final res = await dio.get(
      '/users/$userId/following',
      queryParameters: {'page': page},
    );
    final body = res.data as Map<String, dynamic>;
    final list =
        (body['data'] as List<dynamic>?) ??
        (body['users'] as List<dynamic>?) ??
        [];
    return list
        .map((u) => UserModel.fromJson(u as Map<String, dynamic>))
        .toList();
  }

  /// GET /api/users/search?q=&page=
  Future<List<UserModel>> searchUsers(String query, {int page = 1}) async {
    final res = await dio.get(
      '/users/search',
      queryParameters: {'q': query, 'page': page},
    );
    final body = res.data as Map<String, dynamic>;
    final list =
        (body['data'] as List<dynamic>?) ??
        (body['users'] as List<dynamic>?) ??
        [];
    return list
        .map((u) => UserModel.fromJson(u as Map<String, dynamic>))
        .toList();
  }

  /// GET /api/users/suggested
  Future<List<UserModel>> getSuggestedUsers() async {
    final res = await dio.get('/users/suggested');
    final body = res.data as Map<String, dynamic>;
    final list =
        (body['data'] as List<dynamic>?) ??
        (body['users'] as List<dynamic>?) ??
        [];
    return list
        .map((u) => UserModel.fromJson(u as Map<String, dynamic>))
        .toList();
  }

  /// POST /api/users/<user_id>/block
  Future<Map<String, dynamic>> blockUser(String userId) async {
    final res = await dio.post('/users/$userId/block');
    return res.data as Map<String, dynamic>;
  }

  /// POST /api/users/<user_id>/unblock
  Future<Map<String, dynamic>> unblockUser(String userId) async {
    final res = await dio.post('/users/$userId/unblock');
    return res.data as Map<String, dynamic>;
  }

  /// GET /api/users/me/blocked
  Future<List<UserModel>> getBlockedUsers() async {
    final res = await dio.get('/users/me/blocked');
    final body = res.data as Map<String, dynamic>;
    final list =
        (body['data'] as List<dynamic>?) ??
        (body['users'] as List<dynamic>?) ??
        [];
    return list
        .map((u) => UserModel.fromJson(u as Map<String, dynamic>))
        .toList();
  }

  /// POST /api/users/<user_id>/report
  Future<void> reportUser(
    String userId, {
    required String reason,
    String? description,
  }) async {
    await dio.post(
      '/users/$userId/report',
      data: {
        'reason': reason,
        if (description != null) 'description': description,
      },
    );
  }

  /// POST /api/follow/<user_id>/follow
  Future<Map<String, dynamic>> followUser(String userId) async {
    final res = await dio.post('/follow/$userId/follow');
    return res.data as Map<String, dynamic>;
  }

  /// POST /api/follow/<user_id>/unfollow
  Future<Map<String, dynamic>> unfollowUser(String userId) async {
    final res = await dio.post('/follow/$userId/unfollow');
    return res.data as Map<String, dynamic>;
  }

  /// GET /api/follow/<user_id>/following-status
  Future<Map<String, dynamic>> getFollowingStatus(String userId) async {
    final res = await dio.get('/follow/$userId/following-status');
    return res.data as Map<String, dynamic>;
  }

  /// GET /api/users/user/<username>?page=
  Future<List<VideoModel>> getUserVideos(
    String username, {
    int page = 1,
  }) async {
    final res = await dio.get(
      '/videos/user/$username',
      queryParameters: {'page': page},
    );
    final body = res.data as Map<String, dynamic>;
    final list =
        ((body['data'] as Map<String, dynamic>?)?['videos']
            as List<dynamic>?) ??
        (body['videos'] as List<dynamic>?) ??
        [];
    return list
        .map((v) => VideoModel.fromJson(v as Map<String, dynamic>))
        .toList();
  }
}
