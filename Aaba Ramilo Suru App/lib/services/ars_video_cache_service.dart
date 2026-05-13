import 'package:video_player/video_player.dart';

/// ARS Video Cache Service - preloads and caches videos for fast feed
class ARSVideoCacheService {
  static final ARSVideoCacheService _instance =
      ARSVideoCacheService._internal();
  factory ARSVideoCacheService() => _instance;
  ARSVideoCacheService._internal();

  final Map<String, VideoPlayerController> _controllers = {};
  final int maxCache = 5;

  /// Get or create controller for video URL
  Future<VideoPlayerController> getController(String url) async {
    if (_controllers.containsKey(url)) {
      return _controllers[url]!;
    }

    final controller = VideoPlayerController.networkUrl(Uri.parse(url));
    await controller.initialize();
    controller.setLooping(true);

    _controllers[url] = controller;

    // Remove oldest if cache full
    if (_controllers.length > maxCache) {
      final oldestKey = _controllers.keys.first;
      _controllers[oldestKey]?.dispose();
      _controllers.remove(oldestKey);
    }

    return controller;
  }

  /// Preload video in background
  void preload(String url) {
    if (!_controllers.containsKey(url)) {
      getController(url);
    }
  }

  /// Preload multiple videos starting from index
  void preloadVideos(List<String> urls, int startIndex, {int count = 3}) {
    for (int i = startIndex; i < startIndex + count && i < urls.length; i++) {
      preload(urls[i]);
    }
  }

  /// Check if video is cached
  bool isCached(String url) => _controllers.containsKey(url);

  /// Dispose all controllers
  void disposeAll() {
    for (var c in _controllers.values) {
      c.dispose();
    }
    _controllers.clear();
  }
}
