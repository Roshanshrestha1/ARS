import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../theme/app_theme.dart';
import '../../services/api_service.dart';
import '../../services/wake_lock_service.dart';
import '../../services/ars_video_cache_service.dart';
import '../../models/video_model.dart';
import './widgets/feed_video_card_widget.dart';
import './widgets/feed_tab_bar_widget.dart';
import './feed_mock_data.dart';

class FeedScreen extends StatefulWidget {
  const FeedScreen({super.key});

  @override
  State<FeedScreen> createState() => _FeedScreenState();
}

class _FeedScreenState extends State<FeedScreen> with TickerProviderStateMixin {
  late TabController _tabController;
  late PageController _pageController;
  int _currentVideoIndex = 0;

  // Video cache service for fast loading
  final ARSVideoCacheService _videoCache = ARSVideoCacheService();

  List<VideoModel> _forYouVideos = [];
  List<VideoModel> _followingVideos = [];
  List<VideoModel> _trendingVideos = [];
  bool _isLoadingForYou = true;
  bool _isLoadingFollowing = false;
  bool _isLoadingTrending = false;
  bool _hasMoreForYou = true;
  bool _hasMoreFollowing = true;
  bool _hasMoreTrending = true;
  int _forYouPage = 1;
  int _followingPage = 1;
  int _trendingPage = 1;

  // Fallback mock data for when API is unavailable
  final List<VideoModel> _mockVideos = FeedMockData.mockVideos;

  List<VideoModel> get _currentVideos {
    switch (_tabController.index) {
      case 0:
        return _forYouVideos;
      case 1:
        return _followingVideos;
      case 2:
        return _trendingVideos;
      default:
        return _forYouVideos;
    }
  }

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 3, vsync: this);
    _pageController = PageController();
    _tabController.addListener(() {
      if (_tabController.indexIsChanging) {
        setState(() {
          _currentVideoIndex = 0;
          _pageController.jumpToPage(0);
        });
        if (_tabController.index == 1 && _followingVideos.isEmpty) {
          _loadFollowingFeed();
        }
        if (_tabController.index == 2 && _trendingVideos.isEmpty) {
          _loadTrendingFeed();
        }
      }
    });
    WakeLockService.enable();
    _loadForYouFeed();
    // Preload initial videos
    _preloadVideos();
  }

  // Preload next 3 videos for fast scroll
  void _preloadVideos() {
    final videos = _currentVideos;
    if (videos.isNotEmpty) {
      final urls = videos
          .where((v) => v.videoUrl != null)
          .map((v) => v.videoUrl!)
          .toList();
      _videoCache.preloadVideos(urls, 0, count: 3);
    }
  }

  @override
  void dispose() {
    _tabController.dispose();
    _pageController.dispose();
    WakeLockService.disable();
    super.dispose();
  }

  Future<void> _loadForYouFeed({bool refresh = false}) async {
    if (refresh) {
      setState(() {
        _forYouPage = 1;
        _hasMoreForYou = true;
        _isLoadingForYou = true;
      });
    }
    try {
      final videos = await ApiService.instance.getForYouFeed(page: _forYouPage);
      if (mounted) {
        setState(() {
          if (refresh || _forYouPage == 1) {
            _forYouVideos = videos;
          } else {
            _forYouVideos.addAll(videos);
          }
          _hasMoreForYou = videos.length >= 10;
          _isLoadingForYou = false;
        });
      }
    } catch (_) {
      if (mounted) {
        setState(() {
          if (_forYouVideos.isEmpty) _forYouVideos = _mockVideos;
          _isLoadingForYou = false;
        });
      }
    }
  }

  Future<void> _loadFollowingFeed({bool refresh = false}) async {
    if (refresh) {
      setState(() {
        _followingPage = 1;
        _hasMoreFollowing = true;
        _isLoadingFollowing = true;
      });
    } else {
      setState(() => _isLoadingFollowing = true);
    }
    try {
      final videos = await ApiService.instance.getFollowingFeed(
        page: _followingPage,
      );
      if (mounted) {
        setState(() {
          if (refresh || _followingPage == 1) {
            _followingVideos = videos;
          } else {
            _followingVideos.addAll(videos);
          }
          _hasMoreFollowing = videos.length >= 10;
          _isLoadingFollowing = false;
        });
      }
    } catch (_) {
      if (mounted) setState(() => _isLoadingFollowing = false);
    }
  }

  Future<void> _loadTrendingFeed({bool refresh = false}) async {
    if (refresh) {
      setState(() {
        _trendingPage = 1;
        _hasMoreTrending = true;
        _isLoadingTrending = true;
      });
    } else {
      setState(() => _isLoadingTrending = true);
    }
    try {
      final videos = await ApiService.instance.getTrendingFeed(
        page: _trendingPage,
      );
      if (mounted) {
        setState(() {
          if (refresh || _trendingPage == 1) {
            _trendingVideos = videos;
          } else {
            _trendingVideos.addAll(videos);
          }
          _hasMoreTrending = videos.length >= 10;
          _isLoadingTrending = false;
        });
      }
    } catch (_) {
      if (mounted) {
        setState(() {
          if (_trendingVideos.isEmpty) _trendingVideos = _mockVideos;
          _isLoadingTrending = false;
        });
      }
    }
  }

  void _onPageChanged(int index) {
    setState(() => _currentVideoIndex = index);

    // Preload next videos when approaching end
    final videos = _currentVideos;
    if (index >= videos.length - 3) {
      if (_tabController.index == 0 && _hasMoreForYou && !_isLoadingForYou) {
        _forYouPage++;
        _loadForYouFeed();
      } else if (_tabController.index == 1 &&
          _hasMoreFollowing &&
          !_isLoadingFollowing) {
        _followingPage++;
        _loadFollowingFeed();
      } else if (_tabController.index == 2 &&
          _hasMoreTrending &&
          !_isLoadingTrending) {
        _trendingPage++;
        _loadTrendingFeed();
      }
    }

    // Preload upcoming videos
    if (videos.isNotEmpty && index < videos.length) {
      final urls = videos
          .where((v) => v.videoUrl != null)
          .map((v) => v.videoUrl!)
          .toList();
      _videoCache.preloadVideos(urls, index, count: 3);
    }
  }

  bool get _isCurrentLoading {
    switch (_tabController.index) {
      case 0:
        return _isLoadingForYou;
      case 1:
        return _isLoadingFollowing;
      case 2:
        return _isLoadingTrending;
      default:
        return false;
    }
  }

  @override
  Widget build(BuildContext context) {
    print('APP_START: Building FeedScreen');
    return Scaffold(
      backgroundColor: Colors.black,
      extendBody: true,
      body: Stack(
        children: [
          // Video PageView
          _isCurrentLoading && _currentVideos.isEmpty
              ? const Center(
                  child: CircularProgressIndicator(color: AppTheme.primary),
                )
              : _currentVideos.isEmpty
              ? _EmptyFeedWidget(
                  isFollowing: _tabController.index == 1,
                  onRefresh: () {
                    if (_tabController.index == 0) {
                      _loadForYouFeed(refresh: true);
                    } else if (_tabController.index == 1) {
                      _loadFollowingFeed(refresh: true);
                    } else {
                      _loadTrendingFeed(refresh: true);
                    }
                  },
                )
              : RefreshIndicator(
                  color: AppTheme.primary,
                  backgroundColor: AppTheme.surface,
                  onRefresh: () {
                    if (_tabController.index == 0) {
                      return _loadForYouFeed(refresh: true);
                    } else if (_tabController.index == 1) {
                      return _loadFollowingFeed(refresh: true);
                    } else {
                      return _loadTrendingFeed(refresh: true);
                    }
                  },
                  child: PageView.builder(
                    controller: _pageController,
                    scrollDirection: Axis.vertical,
                    onPageChanged: _onPageChanged,
                    itemCount: _currentVideos.length,
                    itemBuilder: (context, index) {
                      return FeedVideoCardWidget(
                        key: ValueKey(_currentVideos[index].id),
                        video: _currentVideos[index],
                        isActive: index == _currentVideoIndex,
                        onLike: () {},
                        onFollow: () {},
                        showActionButtons: true,
                      );
                    },
                  ),
                ),
          // Tab bar at top
          Positioned(
            top: 0,
            left: 0,
            right: 0,
            child: SafeArea(
              bottom: false,
              child: FeedTabBarWidget(tabController: _tabController),
            ),
          ),
        ],
      ),
    );
  }
}

class _EmptyFeedWidget extends StatelessWidget {
  final bool isFollowing;
  final VoidCallback onRefresh;

  const _EmptyFeedWidget({required this.isFollowing, required this.onRefresh});

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(
            isFollowing
                ? Icons.people_outline_rounded
                : Icons.video_library_outlined,
            color: AppTheme.textMuted,
            size: 64,
          ),
          const SizedBox(height: 16),
          Text(
            isFollowing
                ? 'Follow creators to see their videos'
                : 'No videos yet',
            style: GoogleFonts.manrope(
              fontSize: 16,
              color: AppTheme.textSecondary,
              fontWeight: FontWeight.w600,
            ),
          ),
          const SizedBox(height: 24),
          GestureDetector(
            onTap: onRefresh,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 12),
              decoration: BoxDecoration(
                gradient: AppTheme.primaryGradient,
                borderRadius: BorderRadius.circular(24),
              ),
              child: Text(
                'Refresh',
                style: GoogleFonts.manrope(
                  color: Colors.white,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
