import '../../../models/video_model.dart';

class FeedMockData {
  static final List<VideoModel> mockVideos = [
    VideoModel(
      id: 'mock1',
      userId: 'u1',
      username: 'nepalvibes99',
      displayName: 'Nepal Vibes',
      avatarUrl:
          'https://images.pexels.com/photos/1239291/pexels-photo-1239291.jpeg',
      thumbnailUrl:
          'https://images.pexels.com/photos/2387873/pexels-photo-2387873.jpeg',
      description: 'Kathmandu nights are unreal 🔥 #nepal #nightlife #viral',
      soundName: 'Original Sound - nepalvibes99',
      likesCount: 24800,
      commentsCount: 1243,
      sharesCount: 892,
      viewsCount: 128400,
    ),
    VideoModel(
      id: 'mock2',
      userId: 'u2',
      username: 'himalayan_trek',
      displayName: 'Himalayan Trek',
      avatarUrl: 'https://images.unsplash.com/photo-1551628302-211c92e0d46c',
      thumbnailUrl:
          'https://images.pexels.com/photos/1366909/pexels-photo-1366909.jpeg',
      description:
          'Everest Base Camp in 60 seconds ⛰️ #everest #nepal #trekking',
      soundName: 'Epic Mountain - SoundLib',
      likesCount: 89200,
      commentsCount: 3421,
      sharesCount: 5670,
      viewsCount: 892000,
    ),
    VideoModel(
      id: 'mock3',
      userId: 'u3',
      username: 'foodie_nepal',
      displayName: 'Foodie Nepal',
      avatarUrl:
          'https://images.pexels.com/photos/774909/pexels-photo-774909.jpeg',
      thumbnailUrl:
          'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg',
      description:
          'Dal Bhat power 24 hour 🍛 The best meal in Nepal! #dalbhat #nepalifood',
      soundName: 'Cooking Vibes - FoodChannel',
      likesCount: 45600,
      commentsCount: 2100,
      sharesCount: 1890,
      viewsCount: 345000,
      isLiked: true,
    ),
    VideoModel(
      id: 'mock4',
      userId: 'u4',
      username: 'pokhara_dance',
      displayName: 'Pokhara Dance',
      avatarUrl:
          'https://images.pexels.com/photos/1130626/pexels-photo-1130626.jpeg',
      thumbnailUrl:
          'https://images.pexels.com/photos/2263436/pexels-photo-2263436.jpeg',
      description: 'Lakhe dance at Indra Jatra 🎭 #culture #nepal #festival',
      soundName: 'Traditional Dhol - NepalBeats',
      likesCount: 67300,
      commentsCount: 4200,
      sharesCount: 3100,
      viewsCount: 512000,
      isFollowing: true,
    ),
    VideoModel(
      id: 'mock5',
      userId: 'u5',
      username: 'kathmandu_life',
      displayName: 'Kathmandu Life',
      avatarUrl:
          'https://images.pexels.com/photos/1043471/pexels-photo-1043471.jpeg',
      thumbnailUrl:
          'https://images.pexels.com/photos/1108099/pexels-photo-1108099.jpeg',
      description: 'Monsoon magic in the hills 🌿 #nepal #nature #monsoon',
      soundName: 'Rain Sounds - NatureVibes',
      likesCount: 31200,
      commentsCount: 987,
      sharesCount: 2340,
      viewsCount: 198000,
    ),
  ];
}
