import 'package:cached_network_image/cached_network_image.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../models/comment_model.dart';
import '../../models/video_model.dart';
import '../../services/api_service.dart';
import '../../services/auth_service.dart';
import '../../theme/app_theme.dart';
import '../profile_screen/profile_screen.dart';
import './widgets/video_action_button.dart';
import './widgets/video_comment_tile.dart';

class VideoDetailScreen extends StatefulWidget {
  final VideoModel video;

  const VideoDetailScreen({super.key, required this.video});

  @override
  State<VideoDetailScreen> createState() => _VideoDetailScreenState();
}

class _VideoDetailScreenState extends State<VideoDetailScreen> {
  late VideoModel _video;
  List<CommentModel> _comments = [];
  bool _isLoadingComments = true;
  bool _isLiking = false;
  bool _isSaving = false;
  final TextEditingController _commentController = TextEditingController();
  bool _isPostingComment = false;
  String? _replyToId;
  String? _replyToUsername;
  final ScrollController _scrollController = ScrollController();
  int _commentPage = 1;
  bool _hasMoreComments = true;

  @override
  void initState() {
    super.initState();
    _video = widget.video;
    _loadComments();
    _scrollController.addListener(_onScroll);
  }

  @override
  void dispose() {
    _commentController.dispose();
    _scrollController.dispose();
    super.dispose();
  }

  void _onScroll() {
    if (_scrollController.position.pixels >=
            _scrollController.position.maxScrollExtent - 200 &&
        _hasMoreComments &&
        !_isLoadingComments) {
      _commentPage++;
      _loadComments(append: true);
    }
  }

  Future<void> _loadComments({bool append = false}) async {
    if (!append) setState(() => _isLoadingComments = true);
    try {
      final comments = await ApiService.instance.getComments(
        _video.id,
        page: _commentPage,
      );
      if (mounted) {
        setState(() {
          if (append) {
            _comments.addAll(comments);
          } else {
            _comments = comments;
          }
          _hasMoreComments = comments.length >= 20;
          _isLoadingComments = false;
        });
      }
    } catch (_) {
      if (mounted) setState(() => _isLoadingComments = false);
    }
  }

  Future<void> _toggleLike() async {
    if (_isLiking) return;
    HapticFeedback.lightImpact();
    setState(() {
      _isLiking = true;
      _video = _video.copyWith(
        isLiked: !_video.isLiked,
        likesCount: _video.isLiked
            ? _video.likesCount - 1
            : _video.likesCount + 1,
      );
    });
    try {
      await ApiService.instance.likeVideo(_video.id);
    } catch (_) {
      if (mounted) {
        setState(
          () => _video = _video.copyWith(
            isLiked: !_video.isLiked,
            likesCount: _video.isLiked
                ? _video.likesCount - 1
                : _video.likesCount + 1,
          ),
        );
      }
    } finally {
      if (mounted) setState(() => _isLiking = false);
    }
  }

  Future<void> _toggleSave() async {
    if (_isSaving) return;
    HapticFeedback.lightImpact();
    setState(() {
      _isSaving = true;
      _video = _video.copyWith(isSaved: !_video.isSaved);
    });
    try {
      await ApiService.instance.saveVideo(_video.id);
    } catch (_) {
      if (mounted) {
        setState(() => _video = _video.copyWith(isSaved: !_video.isSaved));
      }
    } finally {
      if (mounted) setState(() => _isSaving = false);
    }
  }

  Future<void> _postComment() async {
    final text = _commentController.text.trim();
    if (text.isEmpty || _isPostingComment) return;
    if (!AuthService().isLoggedIn) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
            'Sign in to comment',
            style: GoogleFonts.manrope(color: Colors.white),
          ),
          backgroundColor: AppTheme.surface,
          behavior: SnackBarBehavior.floating,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(10),
          ),
        ),
      );
      return;
    }
    setState(() => _isPostingComment = true);
    try {
      final comment = await ApiService.instance.postComment(
        _video.id,
        text,
        parentId: _replyToId,
      );
      if (mounted) {
        setState(() {
          _comments.insert(0, comment);
          _video = _video.copyWith(commentsCount: _video.commentsCount + 1);
          _commentController.clear();
          _replyToId = null;
          _replyToUsername = null;
          _isPostingComment = false;
        });
      }
    } catch (_) {
      if (mounted) setState(() => _isPostingComment = false);
    }
  }

  Future<void> _likeComment(int index) async {
    HapticFeedback.lightImpact();
    final comment = _comments[index];
    setState(() {
      _comments[index] = comment.copyWith(
        isLiked: !comment.isLiked,
        likesCount: comment.isLiked
            ? comment.likesCount - 1
            : comment.likesCount + 1,
      );
    });
  }

  String _formatCount(int n) {
    if (n >= 1000000) return '${(n / 1000000).toStringAsFixed(1)}M';
    if (n >= 1000) return '${(n / 1000).toStringAsFixed(1)}K';
    return n.toString();
  }

  String _timeAgo(DateTime? dt) {
    if (dt == null) return '';
    final diff = DateTime.now().difference(dt);
    if (diff.inSeconds < 60) return '${diff.inSeconds}s';
    if (diff.inMinutes < 60) return '${diff.inMinutes}m';
    if (diff.inHours < 24) return '${diff.inHours}h';
    return '${diff.inDays}d';
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppTheme.background,
      body: SafeArea(
        bottom: false,
        child: Column(
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(8, 8, 16, 0),
              child: Row(
                children: [
                  IconButton(
                    icon: const Icon(
                      Icons.arrow_back_ios_new_rounded,
                      color: Colors.white,
                      size: 18,
                    ),
                    onPressed: () => Navigator.pop(context),
                  ),
                  Expanded(
                    child: Text(
                      'Video',
                      style: GoogleFonts.manrope(
                        fontSize: 18,
                        fontWeight: FontWeight.w700,
                        color: Colors.white,
                      ),
                    ),
                  ),
                  IconButton(
                    icon: const Icon(
                      Icons.share_rounded,
                      color: Colors.white,
                      size: 20,
                    ),
                    onPressed: () {},
                  ),
                  IconButton(
                    icon: const Icon(
                      Icons.more_vert_rounded,
                      color: Colors.white,
                      size: 20,
                    ),
                    onPressed: () => _showReportSheet(),
                  ),
                ],
              ),
            ),
            Expanded(
              child: CustomScrollView(
                controller: _scrollController,
                slivers: [
                  SliverToBoxAdapter(child: _buildVideoPreview()),
                  SliverToBoxAdapter(child: _buildVideoInfo()),
                  _buildCommentsList(),
                  const SliverToBoxAdapter(child: SizedBox(height: 100)),
                ],
              ),
            ),
            _buildCommentInput(),
          ],
        ),
      ),
    );
  }

  Widget _buildVideoPreview() {
    return AspectRatio(
      aspectRatio: 9 / 16,
      child: Container(
        color: Colors.black,
        child: Stack(
          fit: StackFit.expand,
          children: [
            if (_video.thumbnailUrl != null)
              CachedNetworkImage(
                imageUrl: _video.thumbnailUrl!,
                fit: BoxFit.cover,
                placeholder: (_, __) =>
                    Container(color: AppTheme.surfaceVariant),
                errorWidget: (_, __, ___) => Container(
                  color: AppTheme.surfaceVariant,
                  child: const Icon(
                    Icons.play_circle_outline,
                    color: AppTheme.textMuted,
                    size: 48,
                  ),
                ),
              ),
            Center(
              child: Container(
                width: 64,
                height: 64,
                decoration: BoxDecoration(
                  color: Colors.black.withAlpha(120),
                  shape: BoxShape.circle,
                ),
                child: const Icon(
                  Icons.play_arrow_rounded,
                  color: Colors.white,
                  size: 36,
                ),
              ),
            ),
            Positioned(
              bottom: 0,
              left: 0,
              right: 0,
              child: Container(
                height: 120,
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.bottomCenter,
                    end: Alignment.topCenter,
                    colors: [Colors.black.withAlpha(200), Colors.transparent],
                  ),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildVideoInfo() {
    return Padding(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          GestureDetector(
            onTap: () => Navigator.push(
              context,
              MaterialPageRoute(
                builder: (_) => ProfileScreen(username: _video.username),
              ),
            ),
            child: Row(
              children: [
                CircleAvatar(
                  radius: 20,
                  backgroundColor: AppTheme.muted,
                  backgroundImage: _video.avatarUrl != null
                      ? CachedNetworkImageProvider(_video.avatarUrl!)
                      : null,
                  child: _video.avatarUrl == null
                      ? Text(
                          _video.username.isNotEmpty
                              ? _video.username[0].toUpperCase()
                              : '?',
                          style: GoogleFonts.manrope(
                            color: Colors.white,
                            fontWeight: FontWeight.w700,
                          ),
                        )
                      : null,
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Text(
                            _video.displayName,
                            style: GoogleFonts.manrope(
                              fontSize: 14,
                              fontWeight: FontWeight.w700,
                              color: Colors.white,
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
                      Text(
                        '@${_video.username}',
                        style: GoogleFonts.manrope(
                          fontSize: 12,
                          color: AppTheme.textSecondary,
                        ),
                      ),
                    ],
                  ),
                ),
                if (!_video.isFollowing)
                  GestureDetector(
                    onTap: () async {
                      if (!AuthService().isLoggedIn) return;
                      try {
                        await ApiService.instance.followUser(_video.userId);
                        if (mounted) {
                          setState(
                            () => _video = _video.copyWith(isFollowing: true),
                          );
                        }
                      } catch (_) {}
                    },
                    child: Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 16,
                        vertical: 7,
                      ),
                      decoration: BoxDecoration(
                        gradient: AppTheme.primaryGradient,
                        borderRadius: BorderRadius.circular(20),
                      ),
                      child: Text(
                        'Follow',
                        style: GoogleFonts.manrope(
                          fontSize: 13,
                          fontWeight: FontWeight.w700,
                          color: Colors.white,
                        ),
                      ),
                    ),
                  ),
              ],
            ),
          ),
          const SizedBox(height: 12),
          Text(
            _video.description,
            style: GoogleFonts.manrope(fontSize: 14, color: Colors.white),
          ),
          if (_video.hashtags.isNotEmpty) ...[
            const SizedBox(height: 8),
            Wrap(
              spacing: 6,
              runSpacing: 4,
              children: _video.hashtags
                  .map(
                    (tag) => Text(
                      '#$tag',
                      style: GoogleFonts.manrope(
                        fontSize: 13,
                        color: AppTheme.blueAccent,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  )
                  .toList(),
            ),
          ],
          if (_video.soundName != null) ...[
            const SizedBox(height: 8),
            Row(
              children: [
                const Icon(
                  Icons.music_note_rounded,
                  color: AppTheme.textSecondary,
                  size: 14,
                ),
                const SizedBox(width: 4),
                Expanded(
                  child: Text(
                    _video.soundName!,
                    style: GoogleFonts.manrope(
                      fontSize: 12,
                      color: AppTheme.textSecondary,
                    ),
                    overflow: TextOverflow.ellipsis,
                  ),
                ),
              ],
            ),
          ],
          const SizedBox(height: 16),
          Row(
            children: [
              VideoActionButton(
                icon: _video.isLiked
                    ? Icons.favorite_rounded
                    : Icons.favorite_border_rounded,
                label: _formatCount(_video.likesCount),
                color: _video.isLiked
                    ? AppTheme.primary
                    : AppTheme.textSecondary,
                onTap: _toggleLike,
              ),
              const SizedBox(width: 20),
              VideoActionButton(
                icon: Icons.chat_bubble_outline_rounded,
                label: _formatCount(_video.commentsCount),
                color: AppTheme.textSecondary,
                onTap: () {},
              ),
              const SizedBox(width: 20),
              VideoActionButton(
                icon: _video.isSaved
                    ? Icons.bookmark_rounded
                    : Icons.bookmark_border_rounded,
                label: 'Save',
                color: _video.isSaved ? AppTheme.gold : AppTheme.textSecondary,
                onTap: _toggleSave,
              ),
              const SizedBox(width: 20),
              VideoActionButton(
                icon: Icons.share_rounded,
                label: _formatCount(_video.sharesCount),
                color: AppTheme.textSecondary,
                onTap: () {},
              ),
              const Spacer(),
              Text(
                '${_formatCount(_video.viewsCount)} views',
                style: GoogleFonts.manrope(
                  fontSize: 12,
                  color: AppTheme.textMuted,
                ),
              ),
            ],
          ),
          const Divider(color: AppTheme.surfaceVariant, height: 24),
          Text(
            '${_formatCount(_video.commentsCount)} Comments',
            style: GoogleFonts.manrope(
              fontSize: 15,
              fontWeight: FontWeight.w700,
              color: Colors.white,
            ),
          ),
          const SizedBox(height: 12),
        ],
      ),
    );
  }

  Widget _buildCommentsList() {
    if (_isLoadingComments) {
      return const SliverToBoxAdapter(
        child: Center(
          child: Padding(
            padding: EdgeInsets.all(32),
            child: CircularProgressIndicator(color: AppTheme.primary),
          ),
        ),
      );
    }
    if (_comments.isEmpty) {
      return SliverToBoxAdapter(
        child: Center(
          child: Padding(
            padding: const EdgeInsets.all(32),
            child: Column(
              children: [
                const Icon(
                  Icons.chat_bubble_outline_rounded,
                  color: AppTheme.textMuted,
                  size: 40,
                ),
                const SizedBox(height: 8),
                Text(
                  'No comments yet',
                  style: GoogleFonts.manrope(
                    fontSize: 14,
                    color: AppTheme.textSecondary,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  'Be the first to comment!',
                  style: GoogleFonts.manrope(
                    fontSize: 12,
                    color: AppTheme.textMuted,
                  ),
                ),
              ],
            ),
          ),
        ),
      );
    }
    return SliverList(
      delegate: SliverChildBuilderDelegate((ctx, i) {
        if (i >= _comments.length) {
          return const Padding(
            padding: EdgeInsets.all(16),
            child: Center(
              child: CircularProgressIndicator(color: AppTheme.primary),
            ),
          );
        }
        final comment = _comments[i];
        return VideoCommentTile(
          comment: comment,
          onLike: () => _likeComment(i),
          onReply: () => setState(() {
            _replyToId = comment.id;
            _replyToUsername = comment.username;
          }),
          timeAgo: _timeAgo(comment.createdAt),
        );
      }, childCount: _comments.length + (_hasMoreComments ? 1 : 0)),
    );
  }

  Widget _buildCommentInput() {
    return Container(
      padding: EdgeInsets.fromLTRB(
        16,
        8,
        16,
        MediaQuery.of(context).viewInsets.bottom + 16,
      ),
      decoration: BoxDecoration(
        color: AppTheme.surface,
        border: Border(
          top: BorderSide(color: AppTheme.surfaceVariant, width: 1),
        ),
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          if (_replyToUsername != null)
            Padding(
              padding: const EdgeInsets.only(bottom: 6),
              child: Row(
                children: [
                  Text(
                    'Replying to @$_replyToUsername',
                    style: GoogleFonts.manrope(
                      fontSize: 12,
                      color: AppTheme.blueAccent,
                    ),
                  ),
                  const Spacer(),
                  GestureDetector(
                    onTap: () => setState(() {
                      _replyToId = null;
                      _replyToUsername = null;
                    }),
                    child: const Icon(
                      Icons.close_rounded,
                      color: AppTheme.textMuted,
                      size: 16,
                    ),
                  ),
                ],
              ),
            ),
          Row(
            children: [
              Expanded(
                child: TextField(
                  controller: _commentController,
                  style: GoogleFonts.manrope(fontSize: 14, color: Colors.white),
                  decoration: InputDecoration(
                    hintText: 'Add a comment...',
                    hintStyle: GoogleFonts.manrope(
                      fontSize: 14,
                      color: AppTheme.textMuted,
                    ),
                    filled: true,
                    fillColor: AppTheme.surfaceVariant,
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(24),
                      borderSide: BorderSide.none,
                    ),
                    contentPadding: const EdgeInsets.symmetric(
                      horizontal: 16,
                      vertical: 10,
                    ),
                  ),
                ),
              ),
              const SizedBox(width: 8),
              GestureDetector(
                onTap: _isPostingComment ? null : _postComment,
                child: Container(
                  width: 40,
                  height: 40,
                  decoration: BoxDecoration(
                    gradient: AppTheme.primaryGradient,
                    shape: BoxShape.circle,
                  ),
                  child: _isPostingComment
                      ? const Center(
                          child: SizedBox(
                            width: 18,
                            height: 18,
                            child: CircularProgressIndicator(
                              color: Colors.white,
                              strokeWidth: 2,
                            ),
                          ),
                        )
                      : const Icon(
                          Icons.send_rounded,
                          color: Colors.white,
                          size: 18,
                        ),
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  void _showReportSheet() {
    showModalBottomSheet(
      context: context,
      backgroundColor: AppTheme.surface,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
      ),
      builder: (_) => Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              width: 40,
              height: 4,
              decoration: BoxDecoration(
                color: AppTheme.muted,
                borderRadius: BorderRadius.circular(2),
              ),
            ),
            const SizedBox(height: 16),
            Text(
              'Report Video',
              style: GoogleFonts.manrope(
                fontSize: 16,
                fontWeight: FontWeight.w700,
                color: Colors.white,
              ),
            ),
            const SizedBox(height: 16),
            ...[
              'Spam',
              'Inappropriate content',
              'Misinformation',
              'Harassment',
              'Other',
            ].map(
              (reason) => ListTile(
                title: Text(
                  reason,
                  style: GoogleFonts.manrope(fontSize: 14, color: Colors.white),
                ),
                onTap: () async {
                  Navigator.pop(context);
                  try {
                    await ApiService.instance.reportContent(
                      type: 'video',
                      targetId: _video.id,
                      reason: reason.toLowerCase(),
                    );
                    if (mounted) {
                      ScaffoldMessenger.of(context).showSnackBar(
                        SnackBar(
                          content: Text(
                            'Report submitted',
                            style: GoogleFonts.manrope(color: Colors.white),
                          ),
                          backgroundColor: AppTheme.success,
                          behavior: SnackBarBehavior.floating,
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(10),
                          ),
                        ),
                      );
                    }
                  } catch (_) {}
                },
              ),
            ),
            const SizedBox(height: 8),
          ],
        ),
      ),
    );
  }
}
