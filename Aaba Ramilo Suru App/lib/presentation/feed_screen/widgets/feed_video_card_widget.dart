import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:video_player/video_player.dart';
import 'package:cached_network_image/cached_network_image.dart';
import '../../../theme/app_theme.dart';
import '../../../models/video_model.dart';
import '../../../services/api_service.dart';
import '../../../services/ars_video_cache_service.dart';
import '../../../services/auth_service.dart';
import '../../../widgets/auth_modal_widget.dart';
import '../../video/comments_sheet.dart';
import '../../video/share_sheet.dart';

class FeedVideoCardWidget extends StatefulWidget {
  final VideoModel video;
  final bool isActive;
  final VoidCallback? onLike;
  final VoidCallback? onFollow;
  final bool showActionButtons;

  const FeedVideoCardWidget({
    super.key,
    required this.video,
    required this.isActive,
    this.onLike,
    this.onFollow,
    this.showActionButtons = true,
  });

  @override
  State<FeedVideoCardWidget> createState() => _FeedVideoCardWidgetState();
}

class _FeedVideoCardWidgetState extends State<FeedVideoCardWidget>
    with SingleTickerProviderStateMixin {
  VideoPlayerController? _controller;
  bool _isInitialized = false;
  bool _isPlaying = false;
  bool _isMuted = false;
  bool _showPlayIcon = false;
  bool _showHeartAnim = false;

  late AnimationController _heartAnimController;
  late Animation<double> _heartScale;
  late Animation<double> _heartOpacity;

  late VideoModel _video;

  @override
  void initState() {
    super.initState();
    _video = widget.video;
    _heartAnimController = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 800),
    );
    _heartScale = TweenSequence([
      TweenSequenceItem(tween: Tween(begin: 0.0, end: 1.4), weight: 40),
      TweenSequenceItem(tween: Tween(begin: 1.4, end: 1.0), weight: 30),
      TweenSequenceItem(tween: Tween(begin: 1.0, end: 0.0), weight: 30),
    ]).animate(_heartAnimController);
    _heartOpacity = TweenSequence([
      TweenSequenceItem(tween: Tween(begin: 0.0, end: 1.0), weight: 20),
      TweenSequenceItem(tween: Tween(begin: 1.0, end: 1.0), weight: 50),
      TweenSequenceItem(tween: Tween(begin: 1.0, end: 0.0), weight: 30),
    ]).animate(_heartAnimController);

    if (widget.isActive && _video.videoUrl != null) {
      _initVideo();
    }
  }

  @override
  void didUpdateWidget(FeedVideoCardWidget oldWidget) {
    super.didUpdateWidget(oldWidget);
    _video = widget.video;
    if (widget.isActive != oldWidget.isActive) {
      if (widget.isActive) {
        if (_video.videoUrl != null && !_isInitialized) {
          _initVideo();
        } else if (_isInitialized) {
          _controller?.play();
          setState(() => _isPlaying = true);
        }
      } else {
        _controller?.pause();
        setState(() => _isPlaying = false);
      }
    }
  }

  Future<void> _initVideo() async {
    if (_video.videoUrl == null) return;
    try {
      // Use cache service for faster loading
      _controller = await ARSVideoCacheService().getController(
        _video.videoUrl!,
      );
      _controller!.setVolume(_isMuted ? 0 : 1);
      if (widget.isActive && mounted) {
        _controller!.play();
        setState(() {
          _isInitialized = true;
          _isPlaying = true;
        });
      } else if (mounted) {
        setState(() => _isInitialized = true);
      }
    } catch (_) {
      if (mounted) setState(() => _isInitialized = false);
    }
  }

  @override
  void dispose() {
    _heartAnimController.dispose();
    _controller?.dispose();
    super.dispose();
  }

  void _togglePlay() {
    if (!_isInitialized) return;
    HapticFeedback.selectionClick();
    if (_isPlaying) {
      _controller?.pause();
    } else {
      _controller?.play();
    }
    setState(() {
      _isPlaying = !_isPlaying;
      _showPlayIcon = true;
    });
    Future.delayed(const Duration(milliseconds: 800), () {
      if (mounted) setState(() => _showPlayIcon = false);
    });
  }

  void _onDoubleTap() {
    _triggerLike();
    _heartAnimController.forward(from: 0);
    setState(() => _showHeartAnim = true);
    Future.delayed(const Duration(milliseconds: 800), () {
      if (mounted) setState(() => _showHeartAnim = false);
    });
  }

  void _triggerLike() async {
    if (!AuthService().isLoggedIn) {
      final result = await showAuthModal(
        context,
        reason: 'Log in to like videos',
      );
      if (result != true) return;
    }
    HapticFeedback.mediumImpact();
    final wasLiked = _video.isLiked;
    setState(() {
      _video = _video.copyWith(
        isLiked: !wasLiked,
        likesCount: wasLiked ? _video.likesCount - 1 : _video.likesCount + 1,
      );
    });
    widget.onLike?.call();
    try {
      await ApiService.instance.likeVideo(_video.id);
    } catch (_) {
      if (mounted) {
        setState(() {
          _video = _video.copyWith(
            isLiked: wasLiked,
            likesCount: wasLiked
                ? _video.likesCount + 1
                : _video.likesCount - 1,
          );
        });
      }
    }
  }

  void _toggleMute() {
    setState(() => _isMuted = !_isMuted);
    _controller?.setVolume(_isMuted ? 0 : 1);
    HapticFeedback.selectionClick();
  }

  void _openComments() {
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (_) => CommentsSheet(
        video: _video,
        onCommentCountChanged: (count) {
          if (mounted) {
            setState(() => _video = _video.copyWith(commentsCount: count));
          }
        },
      ),
    );
  }

  void _openShare() {
    showModalBottomSheet(
      context: context,
      backgroundColor: Colors.transparent,
      builder: (_) => ShareSheet(video: _video),
    );
  }

  String _formatCount(int count) {
    if (count >= 1000000) return '${(count / 1000000).toStringAsFixed(1)}M';
    if (count >= 1000) return '${(count / 1000).toStringAsFixed(1)}K';
    return count.toString();
  }

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: _togglePlay,
      onDoubleTap: _onDoubleTap,
      child: Stack(
        fit: StackFit.expand,
        children: [
          // Video or thumbnail
          _isInitialized && _controller != null
              ? VideoPlayer(_controller!)
              : CachedNetworkImage(
                  imageUrl: _video.thumbnailUrl ?? '',
                  fit: BoxFit.cover,
                  placeholder: (_, __) => Container(color: AppTheme.surface),
                  errorWidget: (_, __, ___) => Container(
                    color: AppTheme.surface,
                    child: const Icon(
                      Icons.play_circle_outline_rounded,
                      color: AppTheme.textMuted,
                      size: 60,
                    ),
                  ),
                ),
          // Gradient overlay
          Positioned.fill(
            child: DecoratedBox(
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                  colors: [
                    Colors.transparent,
                    Colors.transparent,
                    Colors.black.withAlpha(180),
                  ],
                  stops: const [0.0, 0.5, 1.0],
                ),
              ),
            ),
          ),
          // Play/pause icon
          if (_showPlayIcon)
            Center(
              child: AnimatedOpacity(
                opacity: _showPlayIcon ? 1.0 : 0.0,
                duration: const Duration(milliseconds: 200),
                child: Container(
                  width: 72,
                  height: 72,
                  decoration: BoxDecoration(
                    color: Colors.black.withAlpha(120),
                    shape: BoxShape.circle,
                  ),
                  child: Icon(
                    _isPlaying ? Icons.pause_rounded : Icons.play_arrow_rounded,
                    color: Colors.white,
                    size: 40,
                  ),
                ),
              ),
            ),
          // Double-tap heart animation
          if (_showHeartAnim)
            Center(
              child: AnimatedBuilder(
                animation: _heartAnimController,
                builder: (_, __) => Opacity(
                  opacity: _heartOpacity.value,
                  child: Transform.scale(
                    scale: _heartScale.value,
                    child: const Icon(
                      Icons.favorite_rounded,
                      color: Colors.white,
                      size: 100,
                    ),
                  ),
                ),
              ),
            ),
          // Right side action buttons (only if showActionButtons is true)
          if (widget.showActionButtons)
            Positioned(
              right: 12,
              bottom: 120,
              child: Column(
                children: [
                  // Avatar + follow
                  _AvatarWithFollow(
                    avatarUrl: _video.avatarUrl,
                    isFollowing: _video.isFollowing,
                    onFollow: () async {
                      if (!AuthService().isLoggedIn) {
                        final result = await showAuthModal(
                          context,
                          reason: 'Log in to follow creators',
                        );
                        if (result != true) return;
                      }
                      setState(
                        () => _video = _video.copyWith(
                          isFollowing: !_video.isFollowing,
                        ),
                      );
                      widget.onFollow?.call();
                      try {
                        await ApiService.instance.followUser(_video.userId);
                      } catch (_) {
                        if (mounted) {
                          setState(
                            () => _video = _video.copyWith(
                              isFollowing: !_video.isFollowing,
                            ),
                          );
                        }
                      }
                    },
                  ),
                  const SizedBox(height: 20),
                  // Like
                  _ActionButton(
                    icon: _video.isLiked
                        ? Icons.favorite_rounded
                        : Icons.favorite_border_rounded,
                    iconColor: _video.isLiked ? AppTheme.primary : Colors.white,
                    label: _formatCount(_video.likesCount),
                    onTap: _triggerLike,
                  ),
                  const SizedBox(height: 20),
                  // Comment
                  _ActionButton(
                    icon: Icons.chat_bubble_outline_rounded,
                    label: _formatCount(_video.commentsCount),
                    onTap: _openComments,
                  ),
                  const SizedBox(height: 20),
                  // Share
                  _ActionButton(
                    icon: Icons.reply_rounded,
                    label: _formatCount(_video.sharesCount),
                    onTap: _openShare,
                    flipHorizontal: true,
                  ),
                  const SizedBox(height: 20),
                  // Save
                  _ActionButton(
                    icon: _video.isSaved
                        ? Icons.bookmark_rounded
                        : Icons.bookmark_border_rounded,
                    iconColor: _video.isSaved ? AppTheme.gold : Colors.white,
                    label: 'Save',
                    onTap: () async {
                      if (!AuthService().isLoggedIn) {
                        final result = await showAuthModal(
                          context,
                          reason: 'Log in to save videos',
                        );
                        if (result != true) return;
                      }
                      setState(
                        () =>
                            _video = _video.copyWith(isSaved: !_video.isSaved),
                      );
                      try {
                        await ApiService.instance.saveVideo(_video.id);
                      } catch (_) {
                        if (mounted) {
                          setState(
                            () => _video = _video.copyWith(
                              isSaved: !_video.isSaved,
                            ),
                          );
                        }
                      }
                    },
                  ),
                  const SizedBox(height: 20),
                  // Mute
                  _ActionButton(
                    icon: _isMuted
                        ? Icons.volume_off_rounded
                        : Icons.volume_up_rounded,
                    label: _isMuted ? 'Muted' : 'Sound',
                    onTap: _toggleMute,
                  ),
                ],
              ),
            ),
          // Bottom info
          Positioned(
            left: 16,
            right: 80,
            bottom: 100,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                // Username
                Row(
                  children: [
                    Text(
                      '@${_video.username}',
                      style: GoogleFonts.manrope(
                        fontSize: 15,
                        fontWeight: FontWeight.w700,
                        color: Colors.white,
                        shadows: [
                          Shadow(
                            color: Colors.black.withAlpha(120),
                            blurRadius: 4,
                          ),
                        ],
                      ),
                    ),
                    if (_video.isVerified) ...[
                      const SizedBox(width: 4),
                      const Icon(
                        Icons.verified_rounded,
                        color: AppTheme.blueAccent,
                        size: 14,
                      ),
                    ],
                  ],
                ),
                const SizedBox(height: 6),
                // Description
                Text(
                  _video.description,
                  style: GoogleFonts.manrope(
                    fontSize: 13,
                    color: Colors.white,
                    shadows: [
                      Shadow(color: Colors.black.withAlpha(120), blurRadius: 4),
                    ],
                  ),
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                ),
                const SizedBox(height: 8),
                // Sound
                Row(
                  children: [
                    const Icon(
                      Icons.music_note_rounded,
                      color: Colors.white,
                      size: 14,
                    ),
                    const SizedBox(width: 6),
                    Expanded(
                      child: Text(
                        _video.soundName ?? 'Original Sound',
                        style: GoogleFonts.manrope(
                          fontSize: 12,
                          color: Colors.white,
                        ),
                        overflow: TextOverflow.ellipsis,
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
          // Progress bar
          if (_isInitialized && _controller != null)
            Positioned(
              bottom: 90,
              left: 0,
              right: 0,
              child: VideoProgressIndicator(
                _controller!,
                allowScrubbing: true,
                colors: VideoProgressColors(
                  playedColor: AppTheme.primary,
                  bufferedColor: Colors.white.withAlpha(60),
                  backgroundColor: Colors.white.withAlpha(30),
                ),
                padding: EdgeInsets.zero,
              ),
            ),
        ],
      ),
    );
  }
}

class _AvatarWithFollow extends StatelessWidget {
  final String? avatarUrl;
  final bool isFollowing;
  final VoidCallback onFollow;

  const _AvatarWithFollow({
    this.avatarUrl,
    required this.isFollowing,
    required this.onFollow,
  });

  @override
  Widget build(BuildContext context) {
    return Stack(
      clipBehavior: Clip.none,
      alignment: Alignment.bottomCenter,
      children: [
        Container(
          width: 48,
          height: 48,
          decoration: BoxDecoration(
            shape: BoxShape.circle,
            border: Border.all(color: Colors.white, width: 2),
          ),
          child: ClipOval(
            child: avatarUrl != null
                ? CachedNetworkImage(imageUrl: avatarUrl!, fit: BoxFit.cover)
                : Container(
                    color: AppTheme.surfaceVariant,
                    child: const Icon(
                      Icons.person_rounded,
                      color: Colors.white,
                      size: 24,
                    ),
                  ),
          ),
        ),
        Positioned(
          bottom: -10,
          child: GestureDetector(
            onTap: onFollow,
            child: Container(
              width: 22,
              height: 22,
              decoration: BoxDecoration(
                color: isFollowing ? AppTheme.surfaceVariant : AppTheme.primary,
                shape: BoxShape.circle,
                border: Border.all(color: Colors.black, width: 1.5),
              ),
              child: Icon(
                isFollowing ? Icons.check_rounded : Icons.add_rounded,
                color: Colors.white,
                size: 14,
              ),
            ),
          ),
        ),
      ],
    );
  }
}

class _ActionButton extends StatelessWidget {
  final IconData icon;
  final Color? iconColor;
  final String label;
  final VoidCallback onTap;
  final bool flipHorizontal;

  const _ActionButton({
    required this.icon,
    this.iconColor,
    required this.label,
    required this.onTap,
    this.flipHorizontal = false,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: Column(
        children: [
          Transform(
            alignment: Alignment.center,
            transform: flipHorizontal
                ? (Matrix4.identity()..scale(-1.0, 1.0))
                : Matrix4.identity(),
            child: Icon(
              icon,
              color: iconColor ?? Colors.white,
              size: 30,
              shadows: [
                Shadow(color: Colors.black.withAlpha(100), blurRadius: 4),
              ],
            ),
          ),
          const SizedBox(height: 4),
          Text(
            label,
            style: GoogleFonts.manrope(
              fontSize: 11,
              color: Colors.white,
              fontWeight: FontWeight.w600,
              shadows: [
                Shadow(color: Colors.black.withAlpha(100), blurRadius: 4),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
