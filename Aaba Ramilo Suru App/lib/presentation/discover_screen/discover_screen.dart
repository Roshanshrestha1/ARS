import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:cached_network_image/cached_network_image.dart';
import '../../theme/app_theme.dart';
import '../../services/api_service.dart';
import '../../models/video_model.dart';
import '../../models/user_model.dart';

class DiscoverScreen extends StatefulWidget {
  const DiscoverScreen({super.key});

  @override
  State<DiscoverScreen> createState() => _DiscoverScreenState();
}

class _DiscoverScreenState extends State<DiscoverScreen>
    with SingleTickerProviderStateMixin {
  late TabController _searchTabController;
  final TextEditingController _searchController = TextEditingController();
  bool _isSearching = false;
  String _searchQuery = '';
  bool _isLoadingSearch = false;

  List<VideoModel> _searchVideos = [];
  List<UserModel> _searchUsers = [];
  List<String> _searchHashtags = [];

  int _selectedCategoryIndex = 0;

  final List<Map<String, String>> _categories = [
    {'label': 'All', 'emoji': ''},
    {'label': 'Nepal Viral', 'emoji': '🇳🇵'},
    {'label': 'Comedy', 'emoji': '😂'},
    {'label': 'Music', 'emoji': '🎵'},
    {'label': 'Dance', 'emoji': '💃'},
    {'label': 'Food', 'emoji': '🍜'},
    {'label': 'Travel', 'emoji': '✈️'},
  ];

  final List<String> _recentSearches = [
    'nepal dance',
    'kathmandu vlog',
    'dal bhat recipe',
    'everest trek',
  ];

  final List<Map<String, dynamic>> _trendingHashtags = [
    {'tag': '#NepalVibes', 'count': '128M'},
    {'tag': '#KathmanduNights', 'count': '89M'},
    {'tag': '#EverestBasecamp', 'count': '67M'},
    {'tag': '#DalBhatPower', 'count': '45M'},
    {'tag': '#PokhraLake', 'count': '38M'},
    {'tag': '#ThamelStreet', 'count': '29M'},
    {'tag': '#IndraJatra', 'count': '22M'},
    {'tag': '#HimalayanTrek', 'count': '18M'},
  ];

  final List<Map<String, dynamic>> _trendingVideos = [
    {
      'thumbnailUrl':
          'https://images.pexels.com/photos/2387873/pexels-photo-2387873.jpeg',
      'semanticLabel': 'Kathmandu cityscape at night with lights',
      'username': 'nepalvibes99',
      'views': 128400,
    },
    {
      'thumbnailUrl':
          'https://images.pexels.com/photos/1366909/pexels-photo-1366909.jpeg',
      'semanticLabel': 'Himalayan mountain peaks at sunrise',
      'username': 'himalayan_trek',
      'views': 892000,
    },
    {
      'thumbnailUrl':
          'https://images.pexels.com/photos/1640777/pexels-photo-1640777.jpeg',
      'semanticLabel': 'Nepali food spread with dal bhat',
      'username': 'foodie_nepal',
      'views': 345000,
    },
    {
      'thumbnailUrl':
          'https://images.pexels.com/photos/2263436/pexels-photo-2263436.jpeg',
      'semanticLabel': 'Traditional Nepali dance performance',
      'username': 'pokhara_dance',
      'views': 512000,
    },
    {
      'thumbnailUrl':
          'https://images.pexels.com/photos/1108099/pexels-photo-1108099.jpeg',
      'semanticLabel': 'Green rice terraces in Nepal',
      'username': 'kathmandu_life',
      'views': 198000,
    },
    {
      'thumbnailUrl':
          'https://images.pexels.com/photos/1591447/pexels-photo-1591447.jpeg',
      'semanticLabel': 'Prayer flags on mountain pass',
      'username': 'trek_nepal',
      'views': 156000,
    },
  ];

  @override
  void initState() {
    super.initState();
    _searchTabController = TabController(length: 3, vsync: this);
  }

  @override
  void dispose() {
    _searchTabController.dispose();
    _searchController.dispose();
    super.dispose();
  }

  Future<void> _performSearch(String query) async {
    if (query.trim().isEmpty) return;
    setState(() {
      _isLoadingSearch = true;
      _searchQuery = query;
    });
    try {
      final results = await ApiService.instance.search(query);
      if (mounted) {
        setState(() {
          _searchVideos = (results['videos'] as List<dynamic>? ?? [])
              .map((v) => VideoModel.fromJson(v as Map<String, dynamic>))
              .toList();
          _searchUsers = (results['users'] as List<dynamic>? ?? [])
              .map((u) => UserModel.fromJson(u as Map<String, dynamic>))
              .toList();
          _searchHashtags = (results['hashtags'] as List<dynamic>? ?? [])
              .map((h) => h.toString())
              .toList();
          _isLoadingSearch = false;
        });
      }
    } catch (_) {
      if (mounted) setState(() => _isLoadingSearch = false);
    }
  }

  String _formatCount(int count) {
    if (count >= 1000000) return '${(count / 1000000).toStringAsFixed(1)}M';
    if (count >= 1000) return '${(count / 1000).toStringAsFixed(1)}K';
    return count.toString();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppTheme.background,
      body: SafeArea(
        bottom: false,
        child: Column(
          children: [
            // Search bar
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 16, 16, 12),
              child: Row(
                children: [
                  if (_isSearching)
                    GestureDetector(
                      onTap: () {
                        setState(() {
                          _isSearching = false;
                          _searchQuery = '';
                        });
                        _searchController.clear();
                        FocusScope.of(context).unfocus();
                      },
                      child: const Padding(
                        padding: EdgeInsets.only(right: 12),
                        child: Icon(
                          Icons.arrow_back_ios_new_rounded,
                          color: Colors.white,
                          size: 18,
                        ),
                      ),
                    ),
                  Expanded(
                    child: Container(
                      height: 44,
                      decoration: BoxDecoration(
                        color: AppTheme.surfaceVariant,
                        borderRadius: BorderRadius.circular(12),
                      ),
                      child: TextField(
                        controller: _searchController,
                        style: GoogleFonts.manrope(
                          fontSize: 14,
                          color: Colors.white,
                        ),
                        onTap: () => setState(() => _isSearching = true),
                        onSubmitted: _performSearch,
                        decoration: InputDecoration(
                          hintText: 'Search videos, users, hashtags...',
                          prefixIcon: const Icon(
                            Icons.search_rounded,
                            color: AppTheme.textMuted,
                            size: 20,
                          ),
                          suffixIcon: _searchController.text.isNotEmpty
                              ? GestureDetector(
                                  onTap: () {
                                    _searchController.clear();
                                    setState(() => _searchQuery = '');
                                  },
                                  child: const Icon(
                                    Icons.close_rounded,
                                    color: AppTheme.textMuted,
                                    size: 18,
                                  ),
                                )
                              : null,
                          border: InputBorder.none,
                          enabledBorder: InputBorder.none,
                          focusedBorder: InputBorder.none,
                          contentPadding: const EdgeInsets.symmetric(
                            vertical: 12,
                          ),
                        ),
                      ),
                    ),
                  ),
                ],
              ),
            ),
            // Content
            Expanded(
              child: _isSearching && _searchQuery.isNotEmpty
                  ? _SearchResults(
                      tabController: _searchTabController,
                      videos: _searchVideos,
                      users: _searchUsers,
                      hashtags: _searchHashtags,
                      isLoading: _isLoadingSearch,
                      formatCount: _formatCount,
                    )
                  : _isSearching
                  ? _RecentSearches(
                      searches: _recentSearches,
                      onTap: (s) {
                        _searchController.text = s;
                        _performSearch(s);
                      },
                    )
                  : _DiscoverHome(
                      categories: _categories,
                      selectedIndex: _selectedCategoryIndex,
                      onCategorySelected: (i) =>
                          setState(() => _selectedCategoryIndex = i),
                      trendingHashtags: _trendingHashtags,
                      trendingVideos: _trendingVideos,
                      formatCount: _formatCount,
                    ),
            ),
          ],
        ),
      ),
    );
  }
}

class _DiscoverHome extends StatelessWidget {
  final List<Map<String, String>> categories;
  final int selectedIndex;
  final void Function(int) onCategorySelected;
  final List<Map<String, dynamic>> trendingHashtags;
  final List<Map<String, dynamic>> trendingVideos;
  final String Function(int) formatCount;

  const _DiscoverHome({
    required this.categories,
    required this.selectedIndex,
    required this.onCategorySelected,
    required this.trendingHashtags,
    required this.trendingVideos,
    required this.formatCount,
  });

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Category chips
          SizedBox(
            height: 44,
            child: ListView.builder(
              scrollDirection: Axis.horizontal,
              padding: const EdgeInsets.symmetric(horizontal: 16),
              itemCount: categories.length,
              itemBuilder: (ctx, i) {
                final cat = categories[i];
                final isSelected = i == selectedIndex;
                return GestureDetector(
                  onTap: () => onCategorySelected(i),
                  child: Container(
                    margin: const EdgeInsets.only(right: 8),
                    padding: const EdgeInsets.symmetric(
                      horizontal: 16,
                      vertical: 8,
                    ),
                    decoration: BoxDecoration(
                      gradient: isSelected ? AppTheme.primaryGradient : null,
                      color: isSelected ? null : AppTheme.surfaceVariant,
                      borderRadius: BorderRadius.circular(20),
                    ),
                    child: Text(
                      '${cat['emoji']} ${cat['label']}'.trim(),
                      style: GoogleFonts.manrope(
                        fontSize: 13,
                        fontWeight: isSelected
                            ? FontWeight.w700
                            : FontWeight.w500,
                        color: isSelected
                            ? Colors.white
                            : AppTheme.textSecondary,
                      ),
                    ),
                  ),
                );
              },
            ),
          ),
          const SizedBox(height: 20),
          // Trending hashtags
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16),
            child: Text(
              'Trending Hashtags',
              style: GoogleFonts.manrope(
                fontSize: 16,
                fontWeight: FontWeight.w800,
                color: Colors.white,
              ),
            ),
          ),
          const SizedBox(height: 12),
          SizedBox(
            height: 44,
            child: ListView.builder(
              scrollDirection: Axis.horizontal,
              padding: const EdgeInsets.symmetric(horizontal: 16),
              itemCount: trendingHashtags.length,
              itemBuilder: (ctx, i) {
                final tag = trendingHashtags[i];
                return Container(
                  margin: const EdgeInsets.only(right: 8),
                  padding: const EdgeInsets.symmetric(
                    horizontal: 14,
                    vertical: 8,
                  ),
                  decoration: BoxDecoration(
                    color: AppTheme.surfaceVariant,
                    borderRadius: BorderRadius.circular(20),
                    border: Border.all(color: AppTheme.muted.withAlpha(60)),
                  ),
                  child: Row(
                    children: [
                      Text(
                        tag['tag'] as String,
                        style: GoogleFonts.manrope(
                          fontSize: 13,
                          color: AppTheme.primary,
                          fontWeight: FontWeight.w700,
                        ),
                      ),
                      const SizedBox(width: 6),
                      Text(
                        tag['count'] as String,
                        style: GoogleFonts.manrope(
                          fontSize: 11,
                          color: AppTheme.textMuted,
                        ),
                      ),
                    ],
                  ),
                );
              },
            ),
          ),
          const SizedBox(height: 20),
          // Trending videos
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16),
            child: Text(
              'Trending Now',
              style: GoogleFonts.manrope(
                fontSize: 16,
                fontWeight: FontWeight.w800,
                color: Colors.white,
              ),
            ),
          ),
          const SizedBox(height: 12),
          GridView.builder(
            shrinkWrap: true,
            physics: const NeverScrollableScrollPhysics(),
            padding: const EdgeInsets.symmetric(horizontal: 16),
            gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
              crossAxisCount: 2,
              crossAxisSpacing: 8,
              mainAxisSpacing: 8,
              childAspectRatio: 9 / 14,
            ),
            itemCount: trendingVideos.length,
            itemBuilder: (ctx, i) {
              final video = trendingVideos[i];
              return ClipRRect(
                borderRadius: BorderRadius.circular(12),
                child: Stack(
                  fit: StackFit.expand,
                  children: [
                    CachedNetworkImage(
                      imageUrl: video['thumbnailUrl'] as String,
                      fit: BoxFit.cover,
                      placeholder: (_, __) =>
                          Container(color: AppTheme.surfaceVariant),
                    ),
                    Positioned.fill(
                      child: DecoratedBox(
                        decoration: BoxDecoration(
                          gradient: LinearGradient(
                            begin: Alignment.topCenter,
                            end: Alignment.bottomCenter,
                            colors: [
                              Colors.transparent,
                              Colors.black.withAlpha(160),
                            ],
                          ),
                        ),
                      ),
                    ),
                    Positioned(
                      bottom: 8,
                      left: 8,
                      right: 8,
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            '@${video['username']}',
                            style: GoogleFonts.manrope(
                              fontSize: 12,
                              color: Colors.white,
                              fontWeight: FontWeight.w700,
                            ),
                            overflow: TextOverflow.ellipsis,
                          ),
                          Row(
                            children: [
                              const Icon(
                                Icons.play_arrow_rounded,
                                color: Colors.white,
                                size: 12,
                              ),
                              const SizedBox(width: 2),
                              Text(
                                formatCount(video['views'] as int),
                                style: GoogleFonts.manrope(
                                  fontSize: 11,
                                  color: Colors.white,
                                ),
                              ),
                            ],
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              );
            },
          ),
          const SizedBox(height: 100),
        ],
      ),
    );
  }
}

class _RecentSearches extends StatelessWidget {
  final List<String> searches;
  final void Function(String) onTap;

  const _RecentSearches({required this.searches, required this.onTap});

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 16),
          child: Text(
            'Recent Searches',
            style: GoogleFonts.manrope(
              fontSize: 14,
              fontWeight: FontWeight.w700,
              color: AppTheme.textSecondary,
            ),
          ),
        ),
        const SizedBox(height: 8),
        ...searches.map(
          (s) => ListTile(
            leading: const Icon(
              Icons.history_rounded,
              color: AppTheme.textMuted,
              size: 20,
            ),
            title: Text(
              s,
              style: GoogleFonts.manrope(fontSize: 14, color: Colors.white),
            ),
            onTap: () => onTap(s),
          ),
        ),
      ],
    );
  }
}

class _SearchResults extends StatelessWidget {
  final TabController tabController;
  final List<VideoModel> videos;
  final List<UserModel> users;
  final List<String> hashtags;
  final bool isLoading;
  final String Function(int) formatCount;

  const _SearchResults({
    required this.tabController,
    required this.videos,
    required this.users,
    required this.hashtags,
    required this.isLoading,
    required this.formatCount,
  });

  @override
  Widget build(BuildContext context) {
    if (isLoading) {
      return const Center(
        child: CircularProgressIndicator(color: AppTheme.primary),
      );
    }
    return Column(
      children: [
        TabBar(
          controller: tabController,
          indicatorColor: AppTheme.primary,
          labelColor: Colors.white,
          unselectedLabelColor: AppTheme.textMuted,
          tabs: const [
            Tab(text: 'Videos'),
            Tab(text: 'Users'),
            Tab(text: 'Hashtags'),
          ],
        ),
        Expanded(
          child: TabBarView(
            controller: tabController,
            children: [
              // Videos
              videos.isEmpty
                  ? Center(
                      child: Text(
                        'No videos found',
                        style: GoogleFonts.manrope(color: AppTheme.textMuted),
                      ),
                    )
                  : GridView.builder(
                      padding: const EdgeInsets.all(8),
                      gridDelegate:
                          const SliverGridDelegateWithFixedCrossAxisCount(
                            crossAxisCount: 3,
                            crossAxisSpacing: 2,
                            mainAxisSpacing: 2,
                            childAspectRatio: 9 / 16,
                          ),
                      itemCount: videos.length,
                      itemBuilder: (ctx, i) => CachedNetworkImage(
                        imageUrl: videos[i].thumbnailUrl ?? '',
                        fit: BoxFit.cover,
                        placeholder: (_, __) =>
                            Container(color: AppTheme.surfaceVariant),
                      ),
                    ),
              // Users
              users.isEmpty
                  ? Center(
                      child: Text(
                        'No users found',
                        style: GoogleFonts.manrope(color: AppTheme.textMuted),
                      ),
                    )
                  : ListView.builder(
                      itemCount: users.length,
                      itemBuilder: (ctx, i) {
                        final user = users[i];
                        return ListTile(
                          leading: CircleAvatar(
                            backgroundImage: user.avatarUrl != null
                                ? NetworkImage(user.avatarUrl!)
                                : null,
                            child: user.avatarUrl == null
                                ? const Icon(Icons.person_rounded)
                                : null,
                          ),
                          title: Text(
                            user.displayName,
                            style: GoogleFonts.manrope(
                              color: Colors.white,
                              fontWeight: FontWeight.w700,
                            ),
                          ),
                          subtitle: Text(
                            '@${user.username}',
                            style: GoogleFonts.manrope(
                              color: AppTheme.textMuted,
                              fontSize: 12,
                            ),
                          ),
                        );
                      },
                    ),
              // Hashtags
              hashtags.isEmpty
                  ? Center(
                      child: Text(
                        'No hashtags found',
                        style: GoogleFonts.manrope(color: AppTheme.textMuted),
                      ),
                    )
                  : ListView.builder(
                      itemCount: hashtags.length,
                      itemBuilder: (ctx, i) => ListTile(
                        leading: Container(
                          width: 40,
                          height: 40,
                          decoration: BoxDecoration(
                            color: AppTheme.surfaceVariant,
                            shape: BoxShape.circle,
                          ),
                          child: const Icon(
                            Icons.tag_rounded,
                            color: AppTheme.primary,
                            size: 20,
                          ),
                        ),
                        title: Text(
                          hashtags[i],
                          style: GoogleFonts.manrope(
                            color: Colors.white,
                            fontWeight: FontWeight.w700,
                          ),
                        ),
                      ),
                    ),
            ],
          ),
        ),
      ],
    );
  }
}
