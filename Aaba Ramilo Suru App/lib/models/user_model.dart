class UserModel {
  final String id;
  final String username;
  final String displayName;
  final String email;
  final String? avatarUrl;
  final String? coverPhoto;
  final String? bio;
  final String? website;
  final String? country;
  final bool isVerified;
  final bool isPrivate;
  final bool isBanned;
  final String role;
  final int coinsBalance;
  final int followersCount;
  final int followingCount;
  final int likesCount;
  final int videosCount;
  final int totalViews;
  final bool isFollowing;

  const UserModel({
    required this.id,
    required this.username,
    required this.displayName,
    required this.email,
    this.avatarUrl,
    this.coverPhoto,
    this.bio,
    this.website,
    this.country,
    this.isVerified = false,
    this.isPrivate = false,
    this.isBanned = false,
    this.role = 'user',
    this.coinsBalance = 0,
    this.followersCount = 0,
    this.followingCount = 0,
    this.likesCount = 0,
    this.videosCount = 0,
    this.totalViews = 0,
    this.isFollowing = false,
  });

  factory UserModel.fromJson(Map<String, dynamic> json) {
    final stats =
        json['stats'] as Map<String, dynamic>? ??
        json['user_stats'] as Map<String, dynamic>? ??
        {};
    return UserModel(
      id: json['id']?.toString() ?? '',
      username: json['username']?.toString() ?? '',
      displayName:
          json['displayName']?.toString() ??
          json['display_name']?.toString() ??
          '',
      email: json['email']?.toString() ?? '',
      avatarUrl:
          json['avatarUrl']?.toString() ??
          json['avatar_url']?.toString() ??
          json['profile_pic']?.toString(),
      coverPhoto:
          json['coverPhoto']?.toString() ?? json['cover_photo']?.toString(),
      bio: json['bio']?.toString(),
      website: json['website']?.toString(),
      country: json['country']?.toString(),
      isVerified:
          json['isVerified'] as bool? ?? json['is_verified'] as bool? ?? false,
      isPrivate:
          json['isPrivate'] as bool? ?? json['is_private'] as bool? ?? false,
      isBanned:
          json['isBanned'] as bool? ?? json['is_banned'] as bool? ?? false,
      role: json['role']?.toString() ?? 'user',
      coinsBalance:
          (json['coinsBalance'] as int?) ??
          (json['coins_balance'] as int?) ??
          0,
      followersCount:
          (json['followersCount'] as int?) ??
          (json['followers_count'] as int?) ??
          (stats['followers_count'] as int?) ??
          0,
      followingCount:
          (json['followingCount'] as int?) ??
          (json['following_count'] as int?) ??
          (stats['following_count'] as int?) ??
          0,
      likesCount:
          (json['likesCount'] as int?) ??
          (json['likes_count'] as int?) ??
          (stats['likes_count'] as int?) ??
          0,
      videosCount:
          (json['videosCount'] as int?) ??
          (json['videos_count'] as int?) ??
          (stats['videos_count'] as int?) ??
          0,
      totalViews:
          (json['totalViews'] as int?) ??
          (json['total_views'] as int?) ??
          (stats['total_views'] as int?) ??
          0,
      isFollowing:
          json['isFollowing'] as bool? ??
          json['is_following'] as bool? ??
          false,
    );
  }

  Map<String, dynamic> toJson() => {
    'id': id,
    'username': username,
    'displayName': displayName,
    'email': email,
    'avatarUrl': avatarUrl,
    'coverPhoto': coverPhoto,
    'bio': bio,
    'website': website,
    'country': country,
    'isVerified': isVerified,
    'isPrivate': isPrivate,
    'role': role,
    'coinsBalance': coinsBalance,
    'followersCount': followersCount,
    'followingCount': followingCount,
    'likesCount': likesCount,
    'videosCount': videosCount,
    'totalViews': totalViews,
  };

  bool get isAdmin => role == 'admin';

  UserModel copyWith({
    String? id,
    String? username,
    String? displayName,
    String? email,
    String? avatarUrl,
    String? coverPhoto,
    String? bio,
    String? website,
    String? country,
    bool? isVerified,
    bool? isPrivate,
    bool? isBanned,
    String? role,
    int? coinsBalance,
    int? followersCount,
    int? followingCount,
    int? likesCount,
    int? videosCount,
    int? totalViews,
    bool? isFollowing,
  }) {
    return UserModel(
      id: id ?? this.id,
      username: username ?? this.username,
      displayName: displayName ?? this.displayName,
      email: email ?? this.email,
      avatarUrl: avatarUrl ?? this.avatarUrl,
      coverPhoto: coverPhoto ?? this.coverPhoto,
      bio: bio ?? this.bio,
      website: website ?? this.website,
      country: country ?? this.country,
      isVerified: isVerified ?? this.isVerified,
      isPrivate: isPrivate ?? this.isPrivate,
      isBanned: isBanned ?? this.isBanned,
      role: role ?? this.role,
      coinsBalance: coinsBalance ?? this.coinsBalance,
      followersCount: followersCount ?? this.followersCount,
      followingCount: followingCount ?? this.followingCount,
      likesCount: likesCount ?? this.likesCount,
      videosCount: videosCount ?? this.videosCount,
      totalViews: totalViews ?? this.totalViews,
      isFollowing: isFollowing ?? this.isFollowing,
    );
  }
}
