import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:cached_network_image/cached_network_image.dart';
import '../../../theme/app_theme.dart';
import '../../../models/video_model.dart';
import '../../../presentation/video/tiktok_video_player_screen.dart';

class ProfileContentTabsWidget extends StatelessWidget {
  final TabController tabController;
  final List<VideoModel> videos;
  final bool isOwnProfile;

  const ProfileContentTabsWidget({
    super.key,
    required this.tabController,
    required this.videos,
    required this.isOwnProfile,
  });

  @override
  Widget build(BuildContext context) {
    return TabBarView(
      controller: tabController,
      children: [
        _VideoGrid(videos: videos),
        _VideoGrid(videos: const [], emptyMessage: 'No liked videos yet'),
        isOwnProfile
            ? _VideoGrid(videos: const [], emptyMessage: 'No private videos')
            : _PrivateView(),
      ],
    );
  }
}

class _VideoGrid extends StatelessWidget {
  final List<VideoModel> videos;
  final String emptyMessage;

  const _VideoGrid({required this.videos, this.emptyMessage = 'No videos yet'});

  void _openVideoPlayer(
    BuildContext context,
    List<VideoModel> videos,
    int startIndex,
  ) {
    Navigator.of(context).push(
      MaterialPageRoute(
        builder: (context) =>
            TikTokVideoPlayerScreen(videos: videos, initialIndex: startIndex),
      ),
    );
  }

  String _formatCount(int count) {
    if (count >= 1000000) return '${(count / 1000000).toStringAsFixed(1)}M';
    if (count >= 1000) return '${(count / 1000).toStringAsFixed(1)}K';
    return count.toString();
  }

  Widget _buildThumbnailError() {
    return Container(
      color: AppTheme.surfaceVariant,
      child: const Icon(
        Icons.play_circle_outline_rounded,
        color: AppTheme.textMuted,
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    if (videos.isEmpty) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(
              Icons.video_library_outlined,
              color: AppTheme.textMuted,
              size: 48,
            ),
            const SizedBox(height: 12),
            Text(
              emptyMessage,
              style: GoogleFonts.manrope(
                fontSize: 15,
                color: AppTheme.textMuted,
              ),
            ),
          ],
        ),
      );
    }
    return GridView.builder(
      padding: const EdgeInsets.all(1),
      gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
        crossAxisCount: 3,
        crossAxisSpacing: 1,
        mainAxisSpacing: 1,
        childAspectRatio: 9 / 16,
      ),
      itemCount: videos.length,
      itemBuilder: (ctx, i) {
        final video = videos[i];
        return GestureDetector(
          onTap: () => _openVideoPlayer(context, videos, i),
          child: Stack(
            fit: StackFit.expand,
            children: [
              video.thumbnailUrl != null && video.thumbnailUrl!.isNotEmpty
                  ? CachedNetworkImage(
                      imageUrl: video.thumbnailUrl!,
                      fit: BoxFit.cover,
                      placeholder: (_, __) =>
                          Container(color: AppTheme.surfaceVariant),
                      errorWidget: (_, __, ___) => _buildThumbnailError(),
                    )
                  : _buildThumbnailError(),
              Positioned(
                bottom: 4,
                left: 4,
                child: Row(
                  children: [
                    const Icon(
                      Icons.play_arrow_rounded,
                      color: Colors.white,
                      size: 14,
                    ),
                    const SizedBox(width: 2),
                    Text(
                      _formatCount(video.viewsCount),
                      style: GoogleFonts.manrope(
                        fontSize: 11,
                        color: Colors.white,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        );
      },
    );
  }
}

class _PrivateView extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          const Icon(
            Icons.lock_outline_rounded,
            color: AppTheme.textMuted,
            size: 48,
          ),
          const SizedBox(height: 12),
          Text(
            'Private videos',
            style: GoogleFonts.manrope(fontSize: 15, color: AppTheme.textMuted),
          ),
        ],
      ),
    );
  }
}
