import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:video_player/video_player.dart';
import '../../models/video_model.dart';
import '../../services/api_service.dart';
import '../../services/auth_service.dart';
import '../../theme/app_theme.dart';
import '../feed_screen/widgets/feed_video_card_widget.dart';
import './comments_sheet.dart';
import './share_sheet.dart';

class TikTokVideoPlayerScreen extends StatefulWidget {
  final List<VideoModel> videos;
  final int initialIndex;

  const TikTokVideoPlayerScreen({
    super.key,
    required this.videos,
    this.initialIndex = 0,
  });

  @override
  State<TikTokVideoPlayerScreen> createState() =>
      _TikTokVideoPlayerScreenState();
}

class _TikTokVideoPlayerScreenState extends State<TikTokVideoPlayerScreen> {
  late PageController _pageController;
  int _currentIndex = 0;
  bool _showUI = true;
  bool _isFullScreen = true;

  @override
  void initState() {
    super.initState();
    _currentIndex = widget.initialIndex;
    _pageController = PageController(initialPage: widget.initialIndex);

    // Hide status bar for full-screen experience
    SystemChrome.setEnabledSystemUIMode(SystemUiMode.immersiveSticky);
    SystemChrome.setPreferredOrientations([
      DeviceOrientation.portraitUp,
      DeviceOrientation.portraitDown,
    ]);
  }

  @override
  void dispose() {
    _pageController.dispose();
    // Restore system UI
    SystemChrome.setEnabledSystemUIMode(SystemUiMode.edgeToEdge);
    SystemChrome.setPreferredOrientations(DeviceOrientation.values);
    super.dispose();
  }

  void _onPageChanged(int index) {
    setState(() {
      _currentIndex = index;
    });
  }

  void _toggleUI() {
    setState(() {
      _showUI = !_showUI;
    });
  }

  void _onDoubleTap() {
    // Like on double tap
    final video = widget.videos[_currentIndex];
    _likeVideo(video);

    // Show heart animation
    // (Would need to implement animation)
  }

  Future<void> _likeVideo(VideoModel video) async {
    try {
      await ApiService.instance.likeVideo(video.id);
      // Update local state if needed
    } catch (e) {
      print('Error liking video: $e');
    }
  }

  void _openComments(VideoModel video) {
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (context) => CommentsSheet(video: video),
    );
  }

  void _shareVideo(VideoModel video) {
    showModalBottomSheet(
      context: context,
      backgroundColor: Colors.transparent,
      builder: (context) => ShareSheet(video: video),
    );
  }

  void _followUser(VideoModel video) {
    // Implement follow logic
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.black,
      body: Stack(
        children: [
          // Video PageView
          GestureDetector(
            onTap: _toggleUI,
            onDoubleTap: _onDoubleTap,
            onVerticalDragUpdate: (details) {
              // Swipe down to close
              if (details.delta.dy > 20) {
                Navigator.of(context).pop();
              }
            },
            child: PageView.builder(
              controller: _pageController,
              scrollDirection: Axis.vertical,
              onPageChanged: _onPageChanged,
              itemCount: widget.videos.length,
              itemBuilder: (context, index) {
                return FeedVideoCardWidget(
                  key: ValueKey(widget.videos[index].id),
                  video: widget.videos[index],
                  isActive: index == _currentIndex,
                  onLike: () => _likeVideo(widget.videos[index]),
                  onFollow: () => _followUser(widget.videos[index]),
                  showActionButtons:
                      false, // Hide buttons since we have our own
                );
              },
            ),
          ),

          // Top UI (only shown when _showUI is true)
          if (_showUI) _buildTopUI(),

          // Right Side Action Buttons (TikTok style)
          if (_showUI) _buildRightActionButtons(),

          // Bottom UI (video info)
          if (_showUI) _buildBottomUI(),
        ],
      ),
    );
  }

  Widget _buildTopUI() {
    return Positioned(
      top: 0,
      left: 0,
      right: 0,
      child: SafeArea(
        bottom: false,
        child: Container(
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              // Back button
              GestureDetector(
                onTap: () => Navigator.of(context).pop(),
                child: Container(
                  width: 40,
                  height: 40,
                  decoration: BoxDecoration(
                    color: Colors.black54,
                    borderRadius: BorderRadius.circular(20),
                  ),
                  child: const Icon(
                    Icons.arrow_back_rounded,
                    color: Colors.white,
                    size: 24,
                  ),
                ),
              ),

              // Search bar
              Expanded(
                child: Container(
                  margin: const EdgeInsets.symmetric(horizontal: 16),
                  height: 40,
                  decoration: BoxDecoration(
                    color: Colors.black54,
                    borderRadius: BorderRadius.circular(20),
                  ),
                  padding: const EdgeInsets.symmetric(horizontal: 12),
                  child: Row(
                    children: [
                      const Icon(Icons.search, color: Colors.white54, size: 20),
                      const SizedBox(width: 8),
                      Expanded(
                        child: Text(
                          'Find related content',
                          style: TextStyle(color: Colors.white54, fontSize: 14),
                        ),
                      ),
                      Container(
                        height: 20,
                        width: 1,
                        color: Colors.white54,
                        margin: const EdgeInsets.symmetric(horizontal: 8),
                      ),
                      Text(
                        'Search',
                        style: TextStyle(
                          color: Colors.white,
                          fontSize: 14,
                          fontWeight: FontWeight.w500,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildRightActionButtons() {
    final video = widget.videos[_currentIndex];
    final currentUser = AuthService().currentUser;
    final isOwnVideo = currentUser?.id == video.userId;

    return Positioned(
      right: 16,
      bottom: 120,
      child: Column(
        children: [
          // Profile avatar (only for other users' videos)
          if (!isOwnVideo)
            GestureDetector(
              onTap: () => _followUser(video),
              child: Container(
                width: 50,
                height: 50,
                decoration: BoxDecoration(
                  border: Border.all(color: Colors.white, width: 2),
                  borderRadius: BorderRadius.circular(25),
                ),
                child: CircleAvatar(
                  backgroundImage: video.avatarUrl != null
                      ? NetworkImage(video.avatarUrl!)
                      : null,
                  child: video.avatarUrl == null
                      ? const Icon(Icons.person, color: Colors.white)
                      : null,
                ),
              ),
            ),
          if (!isOwnVideo) const SizedBox(height: 20),

          // Like button
          Column(
            children: [
              GestureDetector(
                onTap: () => _likeVideo(video),
                child: Container(
                  width: 50,
                  height: 50,
                  decoration: BoxDecoration(
                    color: Colors.black54,
                    borderRadius: BorderRadius.circular(25),
                  ),
                  child: Icon(
                    video.isLiked ? Icons.favorite : Icons.favorite_border,
                    color: video.isLiked ? Colors.red : Colors.white,
                    size: 28,
                  ),
                ),
              ),
              const SizedBox(height: 4),
              Text(
                '${video.likesCount}',
                style: const TextStyle(
                  color: Colors.white,
                  fontSize: 12,
                  fontWeight: FontWeight.w500,
                ),
              ),
            ],
          ),
          const SizedBox(height: 20),

          // Comment button
          Column(
            children: [
              GestureDetector(
                onTap: () => _openComments(video),
                child: Container(
                  width: 50,
                  height: 50,
                  decoration: BoxDecoration(
                    color: Colors.black54,
                    borderRadius: BorderRadius.circular(25),
                  ),
                  child: const Icon(
                    Icons.chat_bubble_outline_rounded,
                    color: Colors.white,
                    size: 28,
                  ),
                ),
              ),
              const SizedBox(height: 4),
              Text(
                '${video.commentsCount}',
                style: const TextStyle(
                  color: Colors.white,
                  fontSize: 12,
                  fontWeight: FontWeight.w500,
                ),
              ),
            ],
          ),
          const SizedBox(height: 20),

          // Save button (only for other users' videos - users can't save their own videos)
          if (!isOwnVideo)
            Column(
              children: [
                GestureDetector(
                  onTap: () {
                    // TODO: Implement save video functionality
                    print('Save video ${video.id}');
                  },
                  child: Container(
                    width: 50,
                    height: 50,
                    decoration: BoxDecoration(
                      color: Colors.black54,
                      borderRadius: BorderRadius.circular(25),
                    ),
                    child: Icon(
                      video.isSaved ? Icons.bookmark : Icons.bookmark_border_rounded,
                      color: video.isSaved ? AppTheme.gold : Colors.white,
                      size: 28,
                    ),
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  'Save',
                  style: const TextStyle(
                    color: Colors.white,
                    fontSize: 12,
                    fontWeight: FontWeight.w500,
                  ),
                ),
              ],
            ),
          if (!isOwnVideo) const SizedBox(height: 20),

          // Share button
          GestureDetector(
            onTap: () => _shareVideo(video),
            child: Container(
              width: 50,
              height: 50,
              decoration: BoxDecoration(
                color: Colors.black54,
                borderRadius: BorderRadius.circular(25),
              ),
              child: const Icon(
                Icons.share_rounded,
                color: Colors.white,
                size: 28,
              ),
            ),
          ),
          const SizedBox(height: 20),

          // Three dots menu (with different options for own videos)
          GestureDetector(
            onTap: () {
              if (isOwnVideo) {
                _showOwnVideoOptions(video);
              } else {
                _showOtherVideoOptions(video);
              }
            },
            child: Container(
              width: 50,
              height: 50,
              decoration: BoxDecoration(
                color: Colors.black54,
                borderRadius: BorderRadius.circular(25),
              ),
              child: const Icon(
                Icons.more_vert_rounded,
                color: Colors.white,
                size: 28,
              ),
            ),
          ),
        ],
      ),
    );
  }

  void _showOwnVideoOptions(VideoModel video) {
    // TODO: Show options for own video (edit, delete, analytics, etc.)
    print('Show options for own video ${video.id}');
  }

  void _showOtherVideoOptions(VideoModel video) {
    // TODO: Show options for other user's video (report, not interested, etc.)
    print('Show options for other video ${video.id}');
  }

  Widget _buildBottomUI() {
    final video = widget.videos[_currentIndex];

    return Positioned(
      left: 16,
      right: 80,
      bottom: 80,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Username and timestamp
          Row(
            children: [
              Text(
                video.username,
                style: const TextStyle(
                  color: Colors.white,
                  fontSize: 16,
                  fontWeight: FontWeight.w600,
                ),
              ),
              const SizedBox(width: 8),
              Text(
                '· 4h ago',
                style: TextStyle(
                  color: Colors.white.withOpacity(0.7),
                  fontSize: 14,
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),

          // Caption
          Text(
            video.description.isNotEmpty ? video.description : 'No description',
            style: const TextStyle(color: Colors.white, fontSize: 14),
            maxLines: 2,
            overflow: TextOverflow.ellipsis,
          ),
          const SizedBox(height: 8),

          // Hashtags
          if (video.description.contains('#'))
            Text(
              video.description
                  .split(' ')
                  .where((word) => word.startsWith('#'))
                  .join(' '),
              style: TextStyle(
                color: Colors.white.withOpacity(0.7),
                fontSize: 14,
              ),
            ),

          const SizedBox(height: 16),

          // Bottom stats
          Row(
            children: [
              const Icon(
                Icons.play_arrow_rounded,
                color: Colors.white,
                size: 16,
              ),
              const SizedBox(width: 4),
              Text(
                '${video.viewsCount} views',
                style: TextStyle(
                  color: Colors.white.withOpacity(0.7),
                  fontSize: 12,
                ),
              ),
              const Spacer(),
              Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 12,
                  vertical: 6,
                ),
                decoration: BoxDecoration(
                  color: Colors.white.withOpacity(0.1),
                  borderRadius: BorderRadius.circular(20),
                ),
                child: Row(
                  children: [
                    const Icon(
                      Icons.insights_rounded,
                      color: Colors.white,
                      size: 14,
                    ),
                    const SizedBox(width: 4),
                    const Text(
                      'More insights',
                      style: TextStyle(color: Colors.white, fontSize: 12),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }
}
