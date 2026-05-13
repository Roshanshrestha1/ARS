import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../presentation/discover_screen/discover_screen.dart';
import '../presentation/feed_screen/feed_screen.dart';
import '../presentation/inbox_screen/inbox_screen.dart';
import '../presentation/profile_screen/profile_screen.dart';
import '../services/auth_service.dart';
import '../theme/app_theme.dart';
import './nav/nav_bar_widgets.dart';
import 'auth_modal_widget.dart';

class AppShell extends StatefulWidget {
  const AppShell({super.key});

  @override
  State<AppShell> createState() => AppShellState();
}

class AppShellState extends State<AppShell> with TickerProviderStateMixin {
  int _currentIndex = 0;
  bool _hideNavBar = false;

  final List<GlobalKey<NavigatorState>> _navigatorKeys = [
    GlobalKey<NavigatorState>(),
    GlobalKey<NavigatorState>(),
    GlobalKey<NavigatorState>(),
    GlobalKey<NavigatorState>(),
    GlobalKey<NavigatorState>(),
  ];

  void switchToTab(int index) {
    setState(() => _currentIndex = index);
  }

  void setHideNavBar(bool value) {
    if (_hideNavBar != value) {
      setState(() => _hideNavBar = value);
    }
  }

  void _onNavTap(int index) async {
    HapticFeedback.selectionClick();

    if (!AuthService().isLoggedIn && (index == 2 || index == 3 || index == 4)) {
      final reasons = {
        2: 'Log in to upload your videos',
        3: 'Log in to view your inbox',
        4: 'Log in to view your profile',
      };
      final result = await showAuthModal(context, reason: reasons[index]);
      if (result == true) {
        setState(() {
          if (index != 2) _currentIndex = index;
        });
      }
      return;
    }

    if (index == 2) {
      Navigator.pushNamed(context, '/upload-screen');
      return;
    }

    if (_currentIndex == index) {
      _navigatorKeys[index].currentState?.popUntil((route) => route.isFirst);
      return;
    }

    setState(() => _currentIndex = index);
  }

  Widget _buildTabNavigator(int index, Widget screen) {
    return Navigator(
      key: _navigatorKeys[index],
      onGenerateRoute: (settings) =>
          MaterialPageRoute(builder: (_) => screen, settings: settings),
    );
  }

  Future<bool> _onWillPop() async {
    final navigatorKey = _navigatorKeys[_currentIndex];
    if (navigatorKey.currentState?.canPop() == true) {
      navigatorKey.currentState?.pop();
      return false;
    }
    return true;
  }

  @override
  Widget build(BuildContext context) {
    print('APP_START: Building AppShell');
    return WillPopScope(
      onWillPop: _onWillPop,
      child: Scaffold(
        backgroundColor: AppTheme.background,
        extendBody: true,
        body: IndexedStack(
          index: _currentIndex,
          children: [
            _buildTabNavigator(0, const FeedScreen()),
            _buildTabNavigator(1, const DiscoverScreen()),
            const SizedBox.shrink(),
            _buildTabNavigator(3, const InboxScreen()),
            _buildTabNavigator(4, const ProfileScreen()),
          ],
        ),
        bottomNavigationBar: _hideNavBar
            ? null
            : PersistentNavBar(currentIndex: _currentIndex, onTap: _onNavTap),
      ),
    );
  }
}
