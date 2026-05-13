import 'dart:io' if (dart.library.io) 'dart:io';
import 'package:camera/camera.dart';
import 'package:flutter/material.dart';
import 'package:flutter/foundation.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:image_picker/image_picker.dart';
import 'package:video_player/video_player.dart';

import '../../theme/app_theme.dart';
import '../../services/draft_service.dart';
import '../../services/wake_lock_service.dart';
import '../../widgets/app_shell.dart';
import '../upload_screen/upload_screen.dart';

class DraftsScreen extends StatefulWidget {
  const DraftsScreen({super.key});

  @override
  State<DraftsScreen> createState() => _DraftsScreenState();
}

class _DraftsScreenState extends State<DraftsScreen> {
  List<DraftModel> _drafts = [];
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _loadDrafts();
    // Keep screen awake while editing drafts
    WakeLockService.enable();
    // Hide bottom nav bar when DraftsScreen is active
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.findAncestorStateOfType<AppShellState>()?.setHideNavBar(true);
    });
  }

  @override
  void dispose() {
    // Release wake lock when leaving drafts screen
    WakeLockService.disable();
    super.dispose();
  }

  @override
  void deactivate() {
    super.deactivate();
  }

  Future<void> _loadDrafts() async {
    final drafts = await DraftService.loadDrafts();
    if (mounted) {
      setState(() {
        _drafts = drafts;
        _loading = false;
      });
    }
  }

  Future<void> _deleteDraft(String id) async {
    await DraftService.deleteDraft(id);
    await _loadDrafts();
  }

  void _showDeleteConfirmation(DraftModel draft) {
    showModalBottomSheet(
      context: context,
      backgroundColor: Colors.transparent,
      builder: (_) => _DeleteConfirmSheet(
        onDelete: () async {
          Navigator.of(context).pop();
          await _deleteDraft(draft.id);
        },
        onCancel: () => Navigator.of(context).pop(),
      ),
    );
  }

  void _openDraft(DraftModel draft) {
    // Determine if it's a video based on file extension
    final path = draft.filePath.toLowerCase();
    final isVideo =
        path.endsWith('.mp4') ||
        path.endsWith('.mov') ||
        path.endsWith('.avi') ||
        path.endsWith('.mkv') ||
        path.endsWith('.webm') ||
        path.endsWith('.m4v');

    Navigator.of(context)
        .push(
          MaterialPageRoute(
            builder: (_) => PreviewVideoScreen(
              videoFile: XFile(draft.filePath),
              forceIsVideo: isVideo,
            ),
          ),
        )
        .then((_) => _loadDrafts());
  }

  String _timeAgo(DateTime dt) {
    final diff = DateTime.now().difference(dt);
    if (diff.inMinutes < 1) return 'Just now';
    if (diff.inMinutes < 60) return '${diff.inMinutes}m ago';
    if (diff.inHours < 24) return '${diff.inHours}h ago';
    return '${diff.inDays}d ago';
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.black,
      appBar: AppBar(
        backgroundColor: Colors.black,
        elevation: 0,
        leading: GestureDetector(
          onTap: () => Navigator.of(context).pop(),
          child: const Icon(
            Icons.arrow_back_ios_new_rounded,
            color: Colors.white,
            size: 22,
          ),
        ),
        title: Text(
          'Drafts',
          style: GoogleFonts.manrope(
            fontSize: 18,
            fontWeight: FontWeight.w700,
            color: Colors.white,
          ),
        ),
        centerTitle: true,
        actions: [
          if (_drafts.isNotEmpty)
            Padding(
              padding: const EdgeInsets.only(right: 16),
              child: Center(
                child: Text(
                  '${_drafts.length} draft${_drafts.length == 1 ? '' : 's'}',
                  style: GoogleFonts.manrope(
                    fontSize: 13,
                    color: Colors.white54,
                  ),
                ),
              ),
            ),
        ],
      ),
      body: _loading
          ? const Center(
              child: CircularProgressIndicator(color: AppTheme.primary),
            )
          : _drafts.isEmpty
          ? _buildEmpty()
          : _buildGrid(),
    );
  }

  Widget _buildEmpty() {
    return Center(
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Container(
            width: 80,
            height: 80,
            decoration: BoxDecoration(
              color: Colors.white.withAlpha(15),
              shape: BoxShape.circle,
            ),
            child: const Icon(
              Icons.edit_note_rounded,
              color: Colors.white54,
              size: 40,
            ),
          ),
          const SizedBox(height: 20),
          Text(
            'No drafts',
            style: GoogleFonts.manrope(
              fontSize: 20,
              fontWeight: FontWeight.w700,
              color: Colors.white,
            ),
          ),
          const SizedBox(height: 8),
          Text(
            'Save a post as draft to continue editing later',
            style: GoogleFonts.manrope(fontSize: 14, color: Colors.white54),
            textAlign: TextAlign.center,
          ),
        ],
      ),
    );
  }

  Widget _buildGrid() {
    return GridView.builder(
      padding: const EdgeInsets.fromLTRB(2, 2, 2, 20),
      gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
        crossAxisCount: 3,
        crossAxisSpacing: 2,
        mainAxisSpacing: 2,
        childAspectRatio: 0.6,
      ),
      itemCount: _drafts.length,
      itemBuilder: (context, index) {
        final draft = _drafts[index];
        return _DraftGridCard(
          draft: draft,
          timeAgo: _timeAgo(draft.savedAt),
          onTap: () => _openDraft(draft),
          onLongPress: () => _showDeleteConfirmation(draft),
          onMenuDelete: () => _showDeleteConfirmation(draft),
        );
      },
    );
  }
}

// ─── Draft Grid Card ──────────────────────────────────────────────────────────

class _DraftGridCard extends StatelessWidget {
  final DraftModel draft;
  final String timeAgo;
  final VoidCallback onTap;
  final VoidCallback onLongPress;
  final VoidCallback onMenuDelete;

  const _DraftGridCard({
    required this.draft,
    required this.timeAgo,
    required this.onTap,
    required this.onLongPress,
    required this.onMenuDelete,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      onLongPress: onLongPress,
      child: Stack(
        fit: StackFit.expand,
        children: [
          // Thumbnail
          _buildThumbnail(),
          // Dark overlay (ARS draft style)
          Container(
            decoration: BoxDecoration(
              gradient: LinearGradient(
                colors: [
                  Colors.black.withAlpha(20),
                  Colors.black.withAlpha(160),
                ],
                begin: Alignment.topCenter,
                end: Alignment.bottomCenter,
              ),
            ),
          ),
          // Top-right: media type badge
          Positioned(
            top: 6,
            right: 6,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 3),
              decoration: BoxDecoration(
                color: Colors.black.withAlpha(160),
                borderRadius: BorderRadius.circular(4),
              ),
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(
                    draft.isVideo
                        ? Icons.videocam_rounded
                        : Icons.image_rounded,
                    color: Colors.white,
                    size: 10,
                  ),
                  const SizedBox(width: 3),
                  Text(
                    draft.isVideo ? 'Video' : 'Photo',
                    style: GoogleFonts.manrope(
                      fontSize: 9,
                      fontWeight: FontWeight.w600,
                      color: Colors.white,
                    ),
                  ),
                ],
              ),
            ),
          ),
          // Bottom: draft label + time
          Positioned(
            bottom: 0,
            left: 0,
            right: 0,
            child: Container(
              padding: const EdgeInsets.fromLTRB(6, 8, 6, 8),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                mainAxisSize: MainAxisSize.min,
                children: [
                  Container(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 6,
                      vertical: 2,
                    ),
                    decoration: BoxDecoration(
                      color: Colors.white.withAlpha(25),
                      borderRadius: BorderRadius.circular(4),
                      border: Border.all(
                        color: Colors.white.withAlpha(60),
                        width: 0.5,
                      ),
                    ),
                    child: Text(
                      'Draft',
                      style: GoogleFonts.manrope(
                        fontSize: 9,
                        fontWeight: FontWeight.w700,
                        color: Colors.white,
                        letterSpacing: 0.5,
                      ),
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    timeAgo,
                    style: GoogleFonts.manrope(
                      fontSize: 9,
                      color: Colors.white70,
                    ),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                  ),
                ],
              ),
            ),
          ),
          // Top-left: menu icon
          Positioned(
            top: 4,
            left: 4,
            child: GestureDetector(
              onTap: onMenuDelete,
              child: Container(
                width: 28,
                height: 28,
                decoration: BoxDecoration(
                  color: Colors.black.withAlpha(120),
                  shape: BoxShape.circle,
                ),
                child: const Icon(
                  Icons.more_vert_rounded,
                  color: Colors.white,
                  size: 16,
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildThumbnail() {
    // For images: thumbnailPath == filePath, show the image directly
    if (!draft.isVideo) {
      final path = draft.thumbnailPath ?? draft.filePath;
      if (kIsWeb) {
        return Image.network(
          path,
          fit: BoxFit.cover,
          errorBuilder: (_, __, ___) => _placeholder(),
        );
      }
      return Image.file(
        File(path),
        fit: BoxFit.cover,
        errorBuilder: (_, __, ___) => _placeholder(),
      );
    }

    // For videos: render first frame using VideoPlayer
    if (kIsWeb) {
      // On web, try to show the video as a thumbnail via network image fallback
      return _VideoFrameThumbnail(filePath: draft.filePath);
    }
    return _VideoFrameThumbnail(filePath: draft.filePath);
  }

  Widget _placeholder() {
    return Container(
      color: const Color(0xFF1A1A1A),
      child: Center(
        child: Icon(
          draft.isVideo ? Icons.videocam_rounded : Icons.image_rounded,
          color: Colors.white30,
          size: 32,
        ),
      ),
    );
  }
}

// ─── Video Frame Thumbnail ────────────────────────────────────────────────────

class _VideoFrameThumbnail extends StatefulWidget {
  final String filePath;

  const _VideoFrameThumbnail({required this.filePath});

  @override
  State<_VideoFrameThumbnail> createState() => _VideoFrameThumbnailState();
}

class _VideoFrameThumbnailState extends State<_VideoFrameThumbnail> {
  VideoPlayerController? _controller;
  bool _initialized = false;

  @override
  void initState() {
    super.initState();
    _initController();
  }

  Future<void> _initController() async {
    try {
      VideoPlayerController controller;
      if (kIsWeb) {
        controller = VideoPlayerController.networkUrl(
          Uri.parse(widget.filePath),
        );
      } else {
        controller = VideoPlayerController.file(File(widget.filePath));
      }
      _controller = controller;
      await controller.initialize();
      await controller.seekTo(Duration.zero);
      // Pause immediately — we only want the first frame
      await controller.pause();
      if (mounted) {
        setState(() => _initialized = true);
      }
    } catch (_) {
      // Failed to initialize, show placeholder
      if (mounted) setState(() {});
    }
  }

  @override
  void dispose() {
    _controller?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    if (_initialized && _controller != null) {
      return FittedBox(
        fit: BoxFit.cover,
        clipBehavior: Clip.hardEdge,
        child: SizedBox(
          width: _controller!.value.size.width,
          height: _controller!.value.size.height,
          child: VideoPlayer(_controller!),
        ),
      );
    }
    // Loading or error state
    return Container(
      color: const Color(0xFF1A1A1A),
      child: const Center(
        child: Icon(Icons.videocam_rounded, color: Colors.white30, size: 32),
      ),
    );
  }
}

// ─── Delete Confirmation Sheet ────────────────────────────────────────────────

class _DeleteConfirmSheet extends StatelessWidget {
  final VoidCallback onDelete;
  final VoidCallback onCancel;

  const _DeleteConfirmSheet({required this.onDelete, required this.onCancel});

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: const BoxDecoration(
        color: Color(0xFF1C1C1E),
        borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
      ),
      padding: const EdgeInsets.fromLTRB(20, 12, 20, 32),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          // Handle bar
          Container(
            width: 40,
            height: 4,
            decoration: BoxDecoration(
              color: Colors.white24,
              borderRadius: BorderRadius.circular(2),
            ),
          ),
          const SizedBox(height: 20),
          // Icon
          Container(
            width: 56,
            height: 56,
            decoration: BoxDecoration(
              color: Colors.red.withAlpha(30),
              shape: BoxShape.circle,
            ),
            child: const Icon(
              Icons.delete_outline_rounded,
              color: Colors.redAccent,
              size: 28,
            ),
          ),
          const SizedBox(height: 16),
          Text(
            'Delete Draft?',
            style: GoogleFonts.manrope(
              fontSize: 18,
              fontWeight: FontWeight.w700,
              color: Colors.white,
            ),
          ),
          const SizedBox(height: 8),
          Text(
            'This draft will be permanently deleted and cannot be recovered.',
            style: GoogleFonts.manrope(fontSize: 14, color: Colors.white54),
            textAlign: TextAlign.center,
          ),
          const SizedBox(height: 24),
          Row(
            children: [
              Expanded(
                child: GestureDetector(
                  onTap: onCancel,
                  child: Container(
                    height: 50,
                    decoration: BoxDecoration(
                      color: Colors.white.withAlpha(15),
                      borderRadius: BorderRadius.circular(14),
                    ),
                    child: Center(
                      child: Text(
                        'Cancel',
                        style: GoogleFonts.manrope(
                          fontSize: 15,
                          fontWeight: FontWeight.w600,
                          color: Colors.white,
                        ),
                      ),
                    ),
                  ),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: GestureDetector(
                  onTap: onDelete,
                  child: Container(
                    height: 50,
                    decoration: BoxDecoration(
                      color: Colors.redAccent,
                      borderRadius: BorderRadius.circular(14),
                    ),
                    child: Center(
                      child: Text(
                        'Delete',
                        style: GoogleFonts.manrope(
                          fontSize: 15,
                          fontWeight: FontWeight.w600,
                          color: Colors.white,
                        ),
                      ),
                    ),
                  ),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }
}
