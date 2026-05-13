import 'dart:typed_data';

import './media_picker_screen.dart';

// media_picker_web.dart — Web stub for MediaAccessHelper (no photo_manager on web)

/// Album info model (web stub)
class AlbumInfo {
  final String id;
  final String name;
  final int count;

  AlbumInfo({
    required this.id,
    required this.name,
    required this.count,
    dynamic entity,
  });
}

/// Web stub — photo_manager is not available on web
class MediaAccessHelper {
  static Future<bool> requestPermission() async => false;

  static Future<List<AlbumInfo>> loadAlbums() async => [];

  static Future<List<MediaItem>> loadMediaPage({
    AlbumInfo? album,
    required int page,
    required int pageSize,
    required MediaFilter filter,
  }) async => [];

  static Future<Uint8List?> loadThumbnail(MediaItem item) async => null;
}
