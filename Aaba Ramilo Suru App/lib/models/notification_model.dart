class NotificationModel {
  final String id;
  final String type; // like, comment, follow, system
  final String? actorId;
  final String? actorUsername;
  final String? actorDisplayName;
  final String? actorAvatarUrl;
  final String? videoId;
  final String? videoThumbnailUrl;
  final String message;
  final bool isRead;
  final DateTime? createdAt;

  const NotificationModel({
    required this.id,
    required this.type,
    this.actorId,
    this.actorUsername,
    this.actorDisplayName,
    this.actorAvatarUrl,
    this.videoId,
    this.videoThumbnailUrl,
    required this.message,
    this.isRead = false,
    this.createdAt,
  });

  factory NotificationModel.fromJson(Map<String, dynamic> json) {
    final actor = json['actor'] as Map<String, dynamic>? ?? {};
    return NotificationModel(
      id: json['id']?.toString() ?? '',
      type: json['type']?.toString() ?? 'system',
      actorId: json['actorId']?.toString() ?? actor['id']?.toString(),
      actorUsername:
          json['actorUsername']?.toString() ?? actor['username']?.toString(),
      actorDisplayName:
          json['actorDisplayName']?.toString() ??
          actor['displayName']?.toString(),
      actorAvatarUrl:
          json['actorAvatarUrl']?.toString() ?? actor['avatarUrl']?.toString(),
      videoId: json['videoId']?.toString() ?? json['video_id']?.toString(),
      videoThumbnailUrl:
          json['videoThumbnailUrl']?.toString() ??
          json['video_thumbnail_url']?.toString(),
      message: json['message']?.toString() ?? '',
      isRead: json['isRead'] as bool? ?? json['is_read'] as bool? ?? false,
      createdAt: json['createdAt'] != null
          ? DateTime.tryParse(json['createdAt'].toString())
          : null,
    );
  }

  NotificationModel copyWith({bool? isRead}) {
    return NotificationModel(
      id: id,
      type: type,
      actorId: actorId,
      actorUsername: actorUsername,
      actorDisplayName: actorDisplayName,
      actorAvatarUrl: actorAvatarUrl,
      videoId: videoId,
      videoThumbnailUrl: videoThumbnailUrl,
      message: message,
      isRead: isRead ?? this.isRead,
      createdAt: createdAt,
    );
  }
}
