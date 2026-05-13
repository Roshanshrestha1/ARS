class VideoModel {
  final String id;
  final String userId;
  final String username;
  final String displayName;
  final String? avatarUrl;
  final String? videoUrl;
  final String? thumbnailUrl;
  final String description;
  final String? soundName;
  final String? soundArtist;
  final int likesCount;
  final int commentsCount;
  final int sharesCount;
  final int viewsCount;
  final bool isLiked;
  final bool isSaved;
  final bool isFollowing;
  final bool isVerified;
  final List<String> hashtags;
  final String privacy;
  final DateTime? createdAt;

  const VideoModel({
    required this.id,
    required this.userId,
    required this.username,
    required this.displayName,
    this.avatarUrl,
    this.videoUrl,
    this.thumbnailUrl,
    required this.description,
    this.soundName,
    this.soundArtist,
    this.likesCount = 0,
    this.commentsCount = 0,
    this.sharesCount = 0,
    this.viewsCount = 0,
    this.isLiked = false,
    this.isSaved = false,
    this.isFollowing = false,
    this.isVerified = false,
    this.hashtags = const [],
    this.privacy = 'public',
    this.createdAt,
  });

  factory VideoModel.fromJson(Map<String, dynamic> json) {
    final user = json['user'] as Map<String, dynamic>? ?? {};
    return VideoModel(
      id: json['id']?.toString() ?? '',
      userId:
          json['userId']?.toString() ??
          json['user_id']?.toString() ??
          user['id']?.toString() ??
          '',
      username:
          json['username']?.toString() ?? user['username']?.toString() ?? '',
      displayName:
          json['displayName']?.toString() ??
          json['display_name']?.toString() ??
          user['displayName']?.toString() ??
          '',
      avatarUrl:
          json['avatarUrl']?.toString() ??
          json['avatar_url']?.toString() ??
          user['avatarUrl']?.toString(),
      videoUrl: json['videoUrl']?.toString() ?? json['video_url']?.toString(),
      thumbnailUrl:
          json['thumbnailUrl']?.toString() ?? json['thumbnail_url']?.toString(),
      description: json['description']?.toString() ?? '',
      soundName:
          json['soundName']?.toString() ?? json['sound_name']?.toString(),
      soundArtist:
          json['soundArtist']?.toString() ?? json['sound_artist']?.toString(),
      likesCount:
          (json['likesCount'] as int?) ?? (json['likes_count'] as int?) ?? 0,
      commentsCount:
          (json['commentsCount'] as int?) ??
          (json['comments_count'] as int?) ??
          0,
      sharesCount:
          (json['sharesCount'] as int?) ?? (json['shares_count'] as int?) ?? 0,
      viewsCount:
          (json['viewsCount'] as int?) ?? (json['views_count'] as int?) ?? 0,
      isLiked: json['isLiked'] as bool? ?? json['is_liked'] as bool? ?? false,
      isSaved: json['isSaved'] as bool? ?? json['is_saved'] as bool? ?? false,
      isFollowing:
          json['isFollowing'] as bool? ??
          json['is_following'] as bool? ??
          false,
      isVerified:
          json['isVerified'] as bool? ?? json['is_verified'] as bool? ?? false,
      hashtags:
          (json['hashtags'] as List<dynamic>?)
              ?.map((e) => e.toString())
              .toList() ??
          [],
      privacy: json['privacy']?.toString() ?? 'public',
      createdAt: json['createdAt'] != null
          ? DateTime.tryParse(json['createdAt'].toString())
          : null,
    );
  }

  VideoModel copyWith({
    String? id,
    String? userId,
    String? username,
    String? displayName,
    String? avatarUrl,
    String? videoUrl,
    String? thumbnailUrl,
    String? description,
    String? soundName,
    String? soundArtist,
    int? likesCount,
    int? commentsCount,
    int? sharesCount,
    int? viewsCount,
    bool? isLiked,
    bool? isSaved,
    bool? isFollowing,
    bool? isVerified,
    List<String>? hashtags,
    String? privacy,
    DateTime? createdAt,
  }) {
    return VideoModel(
      id: id ?? this.id,
      userId: userId ?? this.userId,
      username: username ?? this.username,
      displayName: displayName ?? this.displayName,
      avatarUrl: avatarUrl ?? this.avatarUrl,
      videoUrl: videoUrl ?? this.videoUrl,
      thumbnailUrl: thumbnailUrl ?? this.thumbnailUrl,
      description: description ?? this.description,
      soundName: soundName ?? this.soundName,
      soundArtist: soundArtist ?? this.soundArtist,
      likesCount: likesCount ?? this.likesCount,
      commentsCount: commentsCount ?? this.commentsCount,
      sharesCount: sharesCount ?? this.sharesCount,
      viewsCount: viewsCount ?? this.viewsCount,
      isLiked: isLiked ?? this.isLiked,
      isSaved: isSaved ?? this.isSaved,
      isFollowing: isFollowing ?? this.isFollowing,
      isVerified: isVerified ?? this.isVerified,
      hashtags: hashtags ?? this.hashtags,
      privacy: privacy ?? this.privacy,
      createdAt: createdAt ?? this.createdAt,
    );
  }
}
