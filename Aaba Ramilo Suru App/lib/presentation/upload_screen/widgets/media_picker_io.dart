
import 'package:flutter/foundation.dart';
import 'package:photo_manager/photo_manager.dart';

import './media_picker_screen.dart';

// media_picker_io.dart — Real device media access using photo_manager (non-web)

/// Album info model
class AlbumInfo {
  final String id;
  final String name;
  final int count;
  final dynamic _entity; // AssetPathEntity

  AlbumInfo({
    required this.id,
    required this.name,
    required this.count,
    required dynamic entity,
  }) : _entity = entity;

  AssetPathEntity get entity => _entity as AssetPathEntity;
}

/// Platform-specific media access helper for Android/iOS
class MediaAccessHelper {
  /// Request permission to access device media
  static Future<bool> requestPermission() async {
    if (kIsWeb) return false;
    try {
      final PermissionState ps = await PhotoManager.requestPermissionExtend();
      return ps == PermissionState.authorized || ps == PermissionState.limited;
    } catch (e) {
      return false;
    }
  }

  /// Load all albums/folders from device
  static Future<List<AlbumInfo>> loadAlbums() async {
    if (kIsWeb) return [];
    try {
      final List<AssetPathEntity> paths = await PhotoManager.getAssetPathList(
        type: RequestType.common,
        filterOption: FilterOptionGroup(
          orders: [
            const OrderOption(type: OrderOptionType.createDate, asc: false),
          ],
        ),
      );

      final List<AlbumInfo> albums = [];
      for (final path in paths) {
        final count = await path.assetCountAsync;
        albums.add(
          AlbumInfo(
            id: path.id,
            name: path.name.isEmpty ? 'All Media' : path.name,
            count: count,
            entity: path,
          ),
        );
      }
      return albums;
    } catch (e) {
      return [];
    }
  }

  /// Load a page of media items from a specific album
  static Future<List<MediaItem>> loadMediaPage({
    AlbumInfo? album,
    required int page,
    required int pageSize,
    required MediaFilter filter,
  }) async {
    if (kIsWeb) return [];
    try {
      List<AssetEntity> assets;

      if (album != null) {
        assets = await album.entity.getAssetListPaged(
          page: page,
          size: pageSize,
        );
      } else {
        // Load from all media
        final paths = await PhotoManager.getAssetPathList(
          type: _filterToRequestType(filter),
        );
        if (paths.isEmpty) return [];
        assets = await paths.first.getAssetListPaged(
          page: page,
          size: pageSize,
        );
      }

      final List<MediaItem> items = [];
      for (final asset in assets) {
        // Filter by type if needed
        if (filter == MediaFilter.videos && asset.type != AssetType.video) {
          continue;
        }
        if (filter == MediaFilter.photos && asset.type != AssetType.image) {
          continue;
        }

        final file = await asset.file;
        if (file == null) continue;

        Duration? duration;
        if (asset.type == AssetType.video) {
          duration = Duration(seconds: asset.duration);
        }

        items.add(
          MediaItem(
            id: asset.id,
            path: file.path,
            isVideo: asset.type == AssetType.video,
            duration: duration,
            width: asset.width,
            height: asset.height,
            createDateTime: asset.createDateTime,
          ),
        );
      }
      return items;
    } catch (e) {
      return [];
    }
  }

  /// Load thumbnail for a media item
  static Future<Uint8List?> loadThumbnail(MediaItem item) async {
    if (kIsWeb) return null;
    try {
      // Find the asset by path
      final List<AssetPathEntity> paths = await PhotoManager.getAssetPathList(
        type: RequestType.common,
      );
      if (paths.isEmpty) return null;

      // Use the asset ID to get thumbnail directly
      final asset = await AssetEntity.fromId(item.id);
      if (asset == null) return null;

      final thumb = await asset.thumbnailDataWithSize(
        const ThumbnailSize(300, 300),
        quality: 80,
      );
      return thumb;
    } catch (e) {
      return null;
    }
  }

  static RequestType _filterToRequestType(MediaFilter filter) {
    switch (filter) {
      case MediaFilter.videos:
        return RequestType.video;
      case MediaFilter.photos:
        return RequestType.image;
      case MediaFilter.all:
        return RequestType.common;
    }
  }
}
