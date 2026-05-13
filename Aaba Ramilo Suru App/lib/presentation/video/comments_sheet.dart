import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../theme/app_theme.dart';
import '../../models/video_model.dart';
import '../../models/comment_model.dart';
import '../../services/api_service.dart';
import '../../services/auth_service.dart';
import '../../widgets/auth_modal_widget.dart';

class CommentsSheet extends StatefulWidget {
  final VideoModel video;
  final void Function(int newCount)? onCommentCountChanged;

  const CommentsSheet({
    super.key,
    required this.video,
    this.onCommentCountChanged,
  });

  @override
  State<CommentsSheet> createState() => _CommentsSheetState();
}

class _CommentsSheetState extends State<CommentsSheet> {
  final _commentController = TextEditingController();
  final _scrollController = ScrollController();
  List<CommentModel> _comments = [];
  bool _isLoading = true;
  bool _isPosting = false;
  int _page = 1;
  bool _hasMore = true;

  @override
  void initState() {
    super.initState();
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
        _scrollController.position.maxScrollExtent - 200) {
      if (_hasMore && !_isLoading) _loadMore();
    }
  }

  Future<void> _loadComments() async {
    setState(() => _isLoading = true);
    try {
      final comments = await ApiService.instance.getComments(
        widget.video.id,
        page: 1,
      );
      if (mounted) {
        setState(() {
          _comments = comments;
          _isLoading = false;
          _hasMore = comments.length >= 20;
        });
      }
    } catch (_) {
      if (mounted) setState(() => _isLoading = false);
    }
  }

  Future<void> _loadMore() async {
    _page++;
    try {
      final more = await ApiService.instance.getComments(
        widget.video.id,
        page: _page,
      );
      if (mounted) {
        setState(() {
          _comments.addAll(more);
          _hasMore = more.length >= 20;
        });
      }
    } catch (_) {}
  }

  Future<void> _postComment() async {
    final text = _commentController.text.trim();
    if (text.isEmpty) return;
    if (!AuthService().isLoggedIn) {
      final result = await showAuthModal(context, reason: 'Log in to comment');
      if (result != true) return;
    }
    setState(() => _isPosting = true);
    HapticFeedback.lightImpact();
    try {
      final comment = await ApiService.instance.postComment(
        widget.video.id,
        text,
      );
      _commentController.clear();
      if (mounted) {
        setState(() {
          _comments.insert(0, comment);
          _isPosting = false;
        });
        widget.onCommentCountChanged?.call(_comments.length);
      }
    } catch (_) {
      if (mounted) setState(() => _isPosting = false);
    }
  }

  Future<void> _likeComment(int index) async {
    if (!AuthService().isLoggedIn) {
      await showAuthModal(context, reason: 'Log in to like comments');
      return;
    }
    final comment = _comments[index];
    setState(() {
      _comments[index] = comment.copyWith(
        isLiked: !comment.isLiked,
        likesCount: comment.isLiked
            ? comment.likesCount - 1
            : comment.likesCount + 1,
      );
    });
    HapticFeedback.selectionClick();
    try {
      await ApiService.instance.deleteComment(comment.id);
    } catch (_) {
      if (mounted) {
        setState(() {
          _comments[index] = comment;
        });
      }
    }
  }

  Future<void> _deleteComment(int index) async {
    final comment = _comments[index];
    setState(() => _comments.removeAt(index));
    try {
      await ApiService.instance.deleteComment(comment.id);
      widget.onCommentCountChanged?.call(_comments.length);
    } catch (_) {
      if (mounted) setState(() => _comments.insert(index, comment));
    }
  }

  String _timeAgo(DateTime? dt) {
    if (dt == null) return '';
    final diff = DateTime.now().difference(dt);
    if (diff.inSeconds < 60) return '${diff.inSeconds}s';
    if (diff.inMinutes < 60) return '${diff.inMinutes}m';
    if (diff.inHours < 24) return '${diff.inHours}h';
    if (diff.inDays < 7) return '${diff.inDays}d';
    return '${(diff.inDays / 7).floor()}w';
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      height: MediaQuery.of(context).size.height * 0.75,
      decoration: const BoxDecoration(
        color: Color(0xFF161616),
        borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
      ),
      child: Column(
        children: [
          // Handle
          Container(
            margin: const EdgeInsets.only(top: 12),
            width: 40,
            height: 4,
            decoration: BoxDecoration(
              color: AppTheme.muted,
              borderRadius: BorderRadius.circular(2),
            ),
          ),
          // Header
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 12, 16, 8),
            child: Row(
              children: [
                Text(
                  '${_comments.length} comments',
                  style: GoogleFonts.manrope(
                    fontSize: 16,
                    fontWeight: FontWeight.w700,
                    color: Colors.white,
                  ),
                ),
                const Spacer(),
                GestureDetector(
                  onTap: () => Navigator.pop(context),
                  child: const Icon(
                    Icons.close_rounded,
                    color: AppTheme.textSecondary,
                    size: 22,
                  ),
                ),
              ],
            ),
          ),
          const Divider(color: AppTheme.surfaceVariant, height: 1),
          // Comments list
          Expanded(
            child: _isLoading
                ? const Center(
                    child: CircularProgressIndicator(color: AppTheme.primary),
                  )
                : _comments.isEmpty
                ? Center(
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        const Icon(
                          Icons.chat_bubble_outline_rounded,
                          color: AppTheme.textMuted,
                          size: 48,
                        ),
                        const SizedBox(height: 12),
                        Text(
                          'No comments yet',
                          style: GoogleFonts.manrope(
                            color: AppTheme.textMuted,
                            fontSize: 15,
                          ),
                        ),
                        const SizedBox(height: 4),
                        Text(
                          'Be the first to comment!',
                          style: GoogleFonts.manrope(
                            color: AppTheme.textMuted,
                            fontSize: 13,
                          ),
                        ),
                      ],
                    ),
                  )
                : ListView.builder(
                    controller: _scrollController,
                    padding: const EdgeInsets.symmetric(
                      horizontal: 16,
                      vertical: 8,
                    ),
                    itemCount: _comments.length + (_hasMore ? 1 : 0),
                    itemBuilder: (ctx, i) {
                      if (i == _comments.length) {
                        return const Center(
                          child: Padding(
                            padding: EdgeInsets.all(16),
                            child: CircularProgressIndicator(
                              color: AppTheme.primary,
                              strokeWidth: 2,
                            ),
                          ),
                        );
                      }
                      final comment = _comments[i];
                      final isOwn =
                          AuthService().currentUser?.id == comment.userId;
                      return _CommentTile(
                        comment: comment,
                        timeAgo: _timeAgo(comment.createdAt),
                        isOwn: isOwn,
                        onLike: () => _likeComment(i),
                        onDelete: isOwn ? () => _deleteComment(i) : null,
                      );
                    },
                  ),
          ),
          // Comment input
          Container(
            padding: EdgeInsets.fromLTRB(
              16,
              12,
              16,
              MediaQuery.of(context).viewInsets.bottom + 16,
            ),
            decoration: BoxDecoration(
              color: AppTheme.surface,
              border: Border(top: BorderSide(color: AppTheme.surfaceVariant)),
            ),
            child: Row(
              children: [
                CircleAvatar(
                  radius: 18,
                  backgroundColor: AppTheme.surfaceVariant,
                  backgroundImage: AuthService().currentUser?.avatarUrl != null
                      ? NetworkImage(AuthService().currentUser!.avatarUrl!)
                      : null,
                  child: AuthService().currentUser?.avatarUrl == null
                      ? const Icon(
                          Icons.person_rounded,
                          color: AppTheme.textMuted,
                          size: 18,
                        )
                      : null,
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: TextField(
                    controller: _commentController,
                    style: GoogleFonts.manrope(
                      fontSize: 14,
                      color: Colors.white,
                    ),
                    decoration: InputDecoration(
                      hintText: 'Add a comment...',
                      contentPadding: const EdgeInsets.symmetric(
                        horizontal: 16,
                        vertical: 10,
                      ),
                      border: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(24),
                        borderSide: BorderSide.none,
                      ),
                      filled: true,
                      fillColor: AppTheme.surfaceVariant,
                    ),
                    maxLines: 1,
                  ),
                ),
                const SizedBox(width: 8),
                GestureDetector(
                  onTap: _isPosting ? null : _postComment,
                  child: Container(
                    width: 40,
                    height: 40,
                    decoration: BoxDecoration(
                      gradient: AppTheme.primaryGradient,
                      shape: BoxShape.circle,
                    ),
                    child: _isPosting
                        ? const Padding(
                            padding: EdgeInsets.all(10),
                            child: CircularProgressIndicator(
                              color: Colors.white,
                              strokeWidth: 2,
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
          ),
        ],
      ),
    );
  }
}

class _CommentTile extends StatelessWidget {
  final CommentModel comment;
  final String timeAgo;
  final bool isOwn;
  final VoidCallback onLike;
  final VoidCallback? onDelete;

  const _CommentTile({
    required this.comment,
    required this.timeAgo,
    required this.isOwn,
    required this.onLike,
    this.onDelete,
  });

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          CircleAvatar(
            radius: 18,
            backgroundColor: AppTheme.surfaceVariant,
            backgroundImage: comment.avatarUrl != null
                ? NetworkImage(comment.avatarUrl!)
                : null,
            child: comment.avatarUrl == null
                ? Text(
                    comment.displayName.isNotEmpty
                        ? comment.displayName[0].toUpperCase()
                        : '?',
                    style: const TextStyle(color: Colors.white, fontSize: 14),
                  )
                : null,
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Text(
                      '@${comment.username}',
                      style: GoogleFonts.manrope(
                        fontSize: 13,
                        fontWeight: FontWeight.w700,
                        color: Colors.white,
                      ),
                    ),
                    const SizedBox(width: 8),
                    Text(
                      timeAgo,
                      style: GoogleFonts.manrope(
                        fontSize: 11,
                        color: AppTheme.textMuted,
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 4),
                Text(
                  comment.text,
                  style: GoogleFonts.manrope(
                    fontSize: 14,
                    color: AppTheme.textSecondary,
                  ),
                ),
                const SizedBox(height: 6),
                Row(
                  children: [
                    GestureDetector(
                      onTap: onLike,
                      child: Row(
                        children: [
                          Icon(
                            comment.isLiked
                                ? Icons.favorite_rounded
                                : Icons.favorite_border_rounded,
                            color: comment.isLiked
                                ? AppTheme.primary
                                : AppTheme.textMuted,
                            size: 14,
                          ),
                          const SizedBox(width: 4),
                          Text(
                            '${comment.likesCount}',
                            style: GoogleFonts.manrope(
                              fontSize: 12,
                              color: AppTheme.textMuted,
                            ),
                          ),
                        ],
                      ),
                    ),
                    if (isOwn && onDelete != null) ...[
                      const SizedBox(width: 16),
                      GestureDetector(
                        onTap: onDelete,
                        child: Text(
                          'Delete',
                          style: GoogleFonts.manrope(
                            fontSize: 12,
                            color: AppTheme.error,
                          ),
                        ),
                      ),
                    ],
                  ],
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
