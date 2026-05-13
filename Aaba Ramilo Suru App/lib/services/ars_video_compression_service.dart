import 'dart:io';
import 'package:video_compress/video_compress.dart';

/// ARS Video Compression Service
/// Compresses videos to 720p for TikTok-style fast loading
class ARSVideoCompressionService {
  static final ARSVideoCompressionService _instance =
      ARSVideoCompressionService._internal();
  factory ARSVideoCompressionService() => _instance;
  ARSVideoCompressionService._internal();

  /// Compress video to 720p (TikTok quality)
  Future<File?> compressTo720p(File videoFile) async {
    try {
      final info = await VideoCompress.compressVideo(
        videoFile.path,
        quality: VideoQuality.MediumQuality,
        deleteOrigin: false,
        includeAudio: true,
      );

      return info?.file;
    } catch (e) {
      print('Video compression error: $e');
      return null;
    }
  }

  /// Compress with custom quality
  Future<File?> compressVideo(
    File videoFile, {
    VideoQuality quality = VideoQuality.MediumQuality,
  }) async {
    try {
      final info = await VideoCompress.compressVideo(
        videoFile.path,
        quality: quality,
        deleteOrigin: false,
        includeAudio: true,
      );

      return info?.file;
    } catch (e) {
      print('Video compression error: $e');
      return null;
    }
  }

  /// Get video info without compressing
  Future<MediaInfo?> getVideoInfo(File videoFile) async {
    try {
      return await VideoCompress.getMediaInfo(videoFile.path);
    } catch (e) {
      return null;
    }
  }

  /// Cancel any ongoing compression
  void cancelCompression() {
    VideoCompress.cancelCompression();
  }

  /// Delete all cached files
  void clearCache() {
    VideoCompress.deleteAllCache();
  }
}

/// Video quality presets
class ARSVideoQuality {
  static const quality720p = VideoQuality.MediumQuality;
  static const quality480p = VideoQuality.LowQuality;
  static const quality1080p = VideoQuality.HighestQuality;
  static const quality1280x720 = VideoQuality.Res1280x720Quality;
  static const quality1920x1080 = VideoQuality.Res1920x1080Quality;
}
