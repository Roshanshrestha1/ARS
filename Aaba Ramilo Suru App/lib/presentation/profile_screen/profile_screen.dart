import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../models/user_model.dart';
import '../../models/video_model.dart';
import '../../services/api_service.dart';
import '../../services/auth_service.dart';
import '../../theme/app_theme.dart';
import '../auth/login_screen.dart';
import '../settings_screen/settings_screen.dart';
import './widgets/profile_action_buttons_widget.dart';
import './widgets/profile_content_tabs_widget.dart';
import './widgets/profile_header_widget.dart';
import './widgets/profile_stats_widget.dart';

class ProfileScreen extends StatefulWidget {
  final String? username; // null = own profile

  const ProfileScreen({super.key, this.username});

  @override
  State<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends State<ProfileScreen>
    with SingleTickerProviderStateMixin {
  late TabController _tabController;
  UserModel? _user;
  List<VideoModel> _videos = [];
  bool _isLoading = true;
  bool _isOwnProfile = true;

  // Mock data for own profile when not logged in
  final Map<String, dynamic> _mockProfile = {
    'displayName': 'Roshan Shrestha',
    'username': 'roshan_britisharmy',
    'avatarUrl':
        'https://images.pexels.com/photos/1043471/pexels-photo-1043471.jpeg',
    'bio': 'Content creator from Nepal 🇳🇵',
    'followersCount': 1,
    'followingCount': 1,
    'likesCount': 0,
    'videosCount': 0,
  };

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 3, vsync: this);
    _loadProfile();
  }

  @override
  void dispose() {
    _tabController.dispose();
    super.dispose();
  }

  Future<void> _loadProfile() async {
    setState(() => _isLoading = true);

    final authService = AuthService();
    final currentUser = authService.currentUser;
    final isLoggedIn = authService.isLoggedIn;

    // Determine if own profile
    _isOwnProfile =
        widget.username == null || widget.username == currentUser?.username;

    try {
      // ALWAYS get videos for own profile when logged in - simplest approach
      if (currentUser != null && isLoggedIn) {
        _user = currentUser;

        // Use the correct endpoint for user videos
        final userId = currentUser.id;
        _videos = await ApiService.instance.getUserVideosById(userId);
        print('Loaded ${_videos.length} videos for user $userId');
      } else if (widget.username != null && widget.username!.isNotEmpty) {
        // Another user's profile
        final targetUsername = widget.username!;
        _user = await ApiService.instance.getUserById(targetUsername);
        if (_user?.id != null) {
          _videos = await ApiService.instance.getUserVideosById(_user!.id);
        }
      } else {
        _user = null;
        _videos = [];
      }
    } catch (e) {
      print('ERROR: $e');
      _videos = [];
    }

    if (mounted) setState(() => _isLoading = false);
  }

  @override
  Widget build(BuildContext context) {
    if (!AuthService().isLoggedIn && _isOwnProfile) {
      return _NotLoggedInView();
    }

    return Scaffold(
      backgroundColor: AppTheme.background,
      body: _isLoading
          ? const Center(
              child: CircularProgressIndicator(color: AppTheme.primary),
            )
          : CustomScrollView(
              slivers: [
                SliverAppBar(
                  backgroundColor: AppTheme.background,
                  pinned: false,
                  floating: true,
                  leading: widget.username != null
                      ? IconButton(
                          icon: const Icon(
                            Icons.arrow_back_ios_new_rounded,
                            color: Colors.white,
                            size: 18,
                          ),
                          onPressed: () => Navigator.pop(context),
                        )
                      : null,
                  actions: [
                    if (_isOwnProfile)
                      IconButton(
                        icon: const Icon(
                          Icons.menu_rounded,
                          color: Colors.white,
                        ),
                        onPressed: () => Navigator.push(
                          context,
                          MaterialPageRoute(
                            builder: (_) => const SettingsScreen(),
                          ),
                        ),
                      ),
                    if (!_isOwnProfile)
                      IconButton(
                        icon: const Icon(
                          Icons.more_vert_rounded,
                          color: Colors.white,
                        ),
                        onPressed: () {},
                      ),
                  ],
                ),
                SliverToBoxAdapter(
                  child: Column(
                    children: [
                      ProfileHeaderWidget(
                        user: _user,
                        mockProfile: _isOwnProfile && _user == null
                            ? _mockProfile
                            : null,
                      ),
                      const SizedBox(height: 16),
                      ProfileStatsWidget(
                        user: _user,
                        mockProfile: _isOwnProfile && _user == null
                            ? _mockProfile
                            : null,
                      ),
                      const SizedBox(height: 16),
                      ProfileActionButtonsWidget(
                        user: _user,
                        isOwnProfile: _isOwnProfile,
                        onFollow: _handleFollow,
                        onEditProfile: _isOwnProfile ? _openEditProfile : null,
                      ),
                      const SizedBox(height: 8),
                    ],
                  ),
                ),
                SliverPersistentHeader(
                  pinned: true,
                  delegate: _TabBarDelegate(
                    TabBar(
                      controller: _tabController,
                      indicatorColor: AppTheme.primary,
                      indicatorWeight: 2,
                      labelColor: Colors.white,
                      unselectedLabelColor: AppTheme.textMuted,
                      tabs: const [
                        Tab(icon: Icon(Icons.grid_on_rounded, size: 20)),
                        Tab(
                          icon: Icon(Icons.favorite_border_rounded, size: 20),
                        ),
                        Tab(icon: Icon(Icons.lock_outline_rounded, size: 20)),
                      ],
                    ),
                  ),
                ),
                SliverFillRemaining(
                  child: ProfileContentTabsWidget(
                    tabController: _tabController,
                    videos: _videos,
                    isOwnProfile: _isOwnProfile,
                  ),
                ),
              ],
            ),
    );
  }

  Future<void> _handleFollow() async {
    if (_user == null) return;
    setState(() => _user = _user!.copyWith(isFollowing: !_user!.isFollowing));
    try {
      await ApiService.instance.followUser(_user!.id);
    } catch (_) {
      if (mounted) {
        setState(
          () => _user = _user!.copyWith(isFollowing: !_user!.isFollowing),
        );
      }
    }
  }

  void _openEditProfile() {
    // Navigate to edit profile
    Navigator.pushNamed(context, '/edit-profile');
  }
}

class _NotLoggedInView extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppTheme.background,
      body: SafeArea(
        child: Center(
          child: Padding(
            padding: const EdgeInsets.all(32),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Container(
                  width: 100,
                  height: 100,
                  decoration: BoxDecoration(
                    color: AppTheme.surfaceVariant,
                    shape: BoxShape.circle,
                  ),
                  child: const Icon(
                    Icons.person_outline_rounded,
                    color: AppTheme.textMuted,
                    size: 50,
                  ),
                ),
                const SizedBox(height: 24),
                Text(
                  'Sign in to view your profile',
                  style: GoogleFonts.manrope(
                    fontSize: 20,
                    fontWeight: FontWeight.w700,
                    color: Colors.white,
                  ),
                  textAlign: TextAlign.center,
                ),
                const SizedBox(height: 12),
                Text(
                  'Create videos, follow creators, and more',
                  style: GoogleFonts.manrope(
                    fontSize: 14,
                    color: AppTheme.textSecondary,
                  ),
                  textAlign: TextAlign.center,
                ),
                const SizedBox(height: 32),
                GestureDetector(
                  onTap: () => Navigator.push(
                    context,
                    MaterialPageRoute(builder: (_) => const LoginScreen()),
                  ),
                  child: Container(
                    height: 50,
                    decoration: BoxDecoration(
                      gradient: AppTheme.primaryGradient,
                      borderRadius: BorderRadius.circular(14),
                    ),
                    child: Center(
                      child: Text(
                        'Sign In',
                        style: GoogleFonts.manrope(
                          fontSize: 16,
                          fontWeight: FontWeight.w700,
                          color: Colors.white,
                        ),
                      ),
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _TabBarDelegate extends SliverPersistentHeaderDelegate {
  final TabBar tabBar;
  _TabBarDelegate(this.tabBar);

  @override
  double get minExtent => tabBar.preferredSize.height;
  @override
  double get maxExtent => tabBar.preferredSize.height;

  @override
  Widget build(
    BuildContext context,
    double shrinkOffset,
    bool overlapsContent,
  ) {
    return Container(color: AppTheme.background, child: tabBar);
  }

  @override
  bool shouldRebuild(_TabBarDelegate oldDelegate) => false;
}
