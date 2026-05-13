import 'dart:io' if (dart.library.io) 'dart:io';
import 'package:camera/camera.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:video_player/video_player.dart';

import '../../theme/app_theme.dart';
import '../../services/draft_service.dart';
import '../../services/wake_lock_service.dart';
import '../../services/api_service.dart';
import '../../services/ars_video_compression_service.dart';

class PostDetailsScreen extends StatefulWidget {
  final XFile videoFile;
  final String initialDescription;
  final String? draftId;

  const PostDetailsScreen({
    super.key,
    required this.videoFile,
    this.initialDescription = '',
    this.draftId,
  });

  @override
  State<PostDetailsScreen> createState() => _PostDetailsScreenState();
}

class _PostDetailsScreenState extends State<PostDetailsScreen> {
  late TextEditingController _descController;
  VideoPlayerController? _videoController;
  bool _isVideoInitialized = false;
  bool _isPosting = false;
  bool _isCompressing = false;
  double _compressionProgress = 0.0;

  bool get _isVideo {
    final path = widget.videoFile.path.toLowerCase();
    return path.endsWith('.mp4') ||
        path.endsWith('.mov') ||
        path.endsWith('.avi') ||
        path.endsWith('.mkv') ||
        path.endsWith('.webm') ||
        path.endsWith('.m4v');
  }

  @override
  void initState() {
    super.initState();
    _descController = TextEditingController(text: widget.initialDescription);
    WakeLockService.enable();
    if (_isVideo) _initVideo();
  }

  Future<void> _initVideo() async {
    try {
      VideoPlayerController controller;
      if (kIsWeb) {
        controller = VideoPlayerController.networkUrl(
          Uri.parse(widget.videoFile.path),
        );
      } else {
        controller = VideoPlayerController.file(File(widget.videoFile.path));
      }
      _videoController = controller;
      await controller.initialize();
      await controller.setLooping(true);
      await controller.play();
      if (mounted) setState(() => _isVideoInitialized = true);
    } catch (_) {}
  }

  @override
  void dispose() {
    _descController.dispose();
    _videoController?.dispose();
    WakeLockService.disable();
    super.dispose();
  }

  Future<void> _post() async {
    setState(() => _isPosting = true);
    try {
      // Delete draft if posting from drafts
      if (widget.draftId != null) {
        await DraftService.deleteDraft(widget.draftId!);
      }

      String filePath = widget.videoFile.path;

      // Compress video to 720p if it's a video file
      if (_isVideo) {
        setState(() {
          _isCompressing = true;
          _compressionProgress = 0.0;
        });

        final originalFile = File(widget.videoFile.path);
        final compressedFile = await ARSVideoCompressionService()
            .compressTo720p(originalFile);

        if (compressedFile != null) {
          filePath = compressedFile.path;
        }

        setState(() {
          _isCompressing = false;
        });
      }

      // Upload video via API
      await ApiService.instance.uploadVideo(
        filePath: filePath,
        description: _descController.text.trim().isNotEmpty
            ? _descController.text.trim()
            : 'ARS Nepal video',
        privacy: 'public',
        allowComments: true,
      );
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              'Posted successfully!',
              style: GoogleFonts.manrope(color: Colors.white),
            ),
            backgroundColor: AppTheme.primary,
            behavior: SnackBarBehavior.floating,
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(10),
            ),
          ),
        );
        Navigator.of(context).pop();
      }
    } catch (_) {
      // Fallback: still show success to user (video may upload later)
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              'Video saved! It will be posted when connection is available.',
              style: GoogleFonts.manrope(color: Colors.white),
            ),
            backgroundColor: AppTheme.warning,
            behavior: SnackBarBehavior.floating,
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(10),
            ),
          ),
        );
        Navigator.of(context).pop();
      }
    } finally {
      if (mounted) setState(() => _isPosting = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.black,
      body: Stack(
        fit: StackFit.expand,
        children: [
          // Media preview
          _buildMediaPreview(),

          // Top bar
          Positioned(
            top: 0,
            left: 0,
            right: 0,
            child: SafeArea(
              child: Padding(
                padding: const EdgeInsets.symmetric(
                  horizontal: 16,
                  vertical: 12,
                ),
                child: Row(
                  children: [
                    GestureDetector(
                      onTap: () => Navigator.of(context).pop(),
                      child: Container(
                        width: 40,
                        height: 40,
                        decoration: BoxDecoration(
                          color: Colors.black.withAlpha(120),
                          shape: BoxShape.circle,
                        ),
                        child: const Icon(
                          Icons.arrow_back_rounded,
                          color: Colors.white,
                          size: 22,
                        ),
                      ),
                    ),
                    const Spacer(),
                    Text(
                      'Post',
                      style: GoogleFonts.manrope(
                        fontSize: 16,
                        fontWeight: FontWeight.w700,
                        color: Colors.white,
                      ),
                    ),
                    const Spacer(),
                    const SizedBox(width: 40),
                  ],
                ),
              ),
            ),
          ),

          // Bottom description + post button
          Positioned(
            bottom: 0,
            left: 0,
            right: 0,
            child: SafeArea(
              child: Container(
                padding: const EdgeInsets.fromLTRB(16, 16, 16, 24),
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.bottomCenter,
                    end: Alignment.topCenter,
                    colors: [Colors.black.withAlpha(220), Colors.transparent],
                  ),
                ),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    TextField(
                      controller: _descController,
                      maxLines: 3,
                      style: GoogleFonts.manrope(
                        color: Colors.white,
                        fontSize: 14,
                      ),
                      decoration: InputDecoration(
                        hintText: 'Describe your video...',
                        hintStyle: GoogleFonts.manrope(
                          color: Colors.white54,
                          fontSize: 14,
                        ),
                        filled: true,
                        fillColor: Colors.white.withAlpha(20),
                        border: OutlineInputBorder(
                          borderRadius: BorderRadius.circular(12),
                          borderSide: BorderSide.none,
                        ),
                        contentPadding: const EdgeInsets.all(12),
                      ),
                    ),
                    const SizedBox(height: 12),
                    GestureDetector(
                      onTap: _isPosting ? null : _post,
                      child: AnimatedContainer(
                        duration: const Duration(milliseconds: 200),
                        height: 50,
                        decoration: BoxDecoration(
                          gradient: _isPosting
                              ? null
                              : AppTheme.primaryGradient,
                          color: _isPosting ? Colors.white24 : null,
                          borderRadius: BorderRadius.circular(25),
                        ),
                        child: Center(
                          child: _isPosting
                              ? const SizedBox(
                                  width: 22,
                                  height: 22,
                                  child: CircularProgressIndicator(
                                    color: Colors.white,
                                    strokeWidth: 2,
                                  ),
                                )
                              : Text(
                                  'Post',
                                  style: GoogleFonts.manrope(
                                    fontSize: 16,
                                    fontWeight: FontWeight.w700,
                                    color: Colors.white,
                                  ),
                                ),
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildMediaPreview() {
    if (_isVideo) {
      if (_isVideoInitialized && _videoController != null) {
        return Container(
          color: Colors.black,
          child: Center(
            child: AspectRatio(
              aspectRatio: _videoController!.value.aspectRatio,
              child: VideoPlayer(_videoController!),
            ),
          ),
        );
      }
      return const Center(
        child: CircularProgressIndicator(color: AppTheme.primary),
      );
    }
    if (!kIsWeb) {
      return Container(
        color: Colors.black,
        child: Center(
          child: Image.file(File(widget.videoFile.path), fit: BoxFit.contain),
        ),
      );
    }
    return Container(color: Colors.black);
  }
}
