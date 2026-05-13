import 'package:dio/dio.dart';

class CoinsApi {
  final Dio dio;
  CoinsApi(this.dio);

  Future<List<Map<String, dynamic>>> getCoinPackages() async {
    final res = await dio.get('/coins/packages');
    final body = res.data as Map<String, dynamic>;
    final list =
        (body['data'] as List<dynamic>?) ??
        (body['packages'] as List<dynamic>?) ??
        [];
    return list.map((p) => p as Map<String, dynamic>).toList();
  }

  Future<List<Map<String, dynamic>>> getCoinTransactions() async {
    final res = await dio.get('/coins/transactions');
    final body = res.data as Map<String, dynamic>;
    final list =
        (body['data'] as List<dynamic>?) ??
        (body['transactions'] as List<dynamic>?) ??
        [];
    return list.map((t) => t as Map<String, dynamic>).toList();
  }

  Future<Map<String, dynamic>> purchaseCoins(String packageId) async {
    final res = await dio.post(
      '/coins/purchase',
      data: {'package_id': packageId},
    );
    return res.data as Map<String, dynamic>;
  }

  Future<Map<String, dynamic>> giftCoins({
    required String receiverId,
    required String giftId,
    String? videoId,
  }) async {
    final res = await dio.post(
      '/coins/gift',
      data: {
        'receiver_id': receiverId,
        'gift_id': giftId,
        if (videoId != null) 'video_id': videoId,
      },
    );
    return res.data as Map<String, dynamic>;
  }

  Future<List<Map<String, dynamic>>> getGifts() async {
    final res = await dio.get('/coins/gifts');
    final body = res.data as Map<String, dynamic>;
    final list =
        (body['data'] as List<dynamic>?) ??
        (body['gifts'] as List<dynamic>?) ??
        [];
    return list.map((g) => g as Map<String, dynamic>).toList();
  }
}
