import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../services/api_service.dart';
import '../../services/auth_service.dart';
import '../../theme/app_theme.dart';
import '../auth/login_screen.dart';
import './widgets/buy_coins_tab.dart';
import './widgets/coins_tabs.dart';

class CoinsScreen extends StatefulWidget {
  const CoinsScreen({super.key});

  @override
  State<CoinsScreen> createState() => _CoinsScreenState();
}

class _CoinsScreenState extends State<CoinsScreen>
    with SingleTickerProviderStateMixin {
  late TabController _tabController;
  List<Map<String, dynamic>> _packages = [];
  List<Map<String, dynamic>> _transactions = [];
  List<Map<String, dynamic>> _gifts = [];
  bool _isLoadingPackages = true;
  bool _isLoadingTransactions = false;
  bool _isPurchasing = false;

  final List<Map<String, dynamic>> _mockPackages = [
    {
      'id': 'p1',
      'name': 'Starter Pack',
      'coins': 100,
      'price': 99,
      'currency': 'NPR',
      'is_popular': false,
      'bonus': 0,
    },
    {
      'id': 'p2',
      'name': 'Popular Pack',
      'coins': 500,
      'price': 449,
      'currency': 'NPR',
      'is_popular': true,
      'bonus': 50,
    },
    {
      'id': 'p3',
      'name': 'Value Pack',
      'coins': 1000,
      'price': 849,
      'currency': 'NPR',
      'is_popular': false,
      'bonus': 150,
    },
    {
      'id': 'p4',
      'name': 'Premium Pack',
      'coins': 5000,
      'price': 3999,
      'currency': 'NPR',
      'is_popular': false,
      'bonus': 1000,
    },
  ];

  final List<Map<String, dynamic>> _mockGifts = [
    {'id': 'g1', 'name': 'Rose', 'emoji': '🌹', 'coins_cost': 5},
    {'id': 'g2', 'name': 'Heart', 'emoji': '❤️', 'coins_cost': 10},
    {'id': 'g3', 'name': 'Star', 'emoji': '⭐', 'coins_cost': 20},
    {'id': 'g4', 'name': 'Crown', 'emoji': '👑', 'coins_cost': 50},
    {'id': 'g5', 'name': 'Diamond', 'emoji': '💎', 'coins_cost': 100},
    {'id': 'g6', 'name': 'Rocket', 'emoji': '🚀', 'coins_cost': 200},
    {'id': 'g7', 'name': 'Trophy', 'emoji': '🏆', 'coins_cost': 500},
    {'id': 'g8', 'name': 'Lion', 'emoji': '🦁', 'coins_cost': 1000},
  ];

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 3, vsync: this);
    _tabController.addListener(() {
      if (_tabController.index == 1 && _transactions.isEmpty) {
        _loadTransactions();
      }
    });
    _loadPackages();
    _loadGifts();
  }

  @override
  void dispose() {
    _tabController.dispose();
    super.dispose();
  }

  Future<void> _loadPackages() async {
    setState(() => _isLoadingPackages = true);
    try {
      final packages = await ApiService.instance.getCoinPackages();
      if (mounted) {
        setState(() {
          _packages = packages.isNotEmpty ? packages : _mockPackages;
          _isLoadingPackages = false;
        });
      }
    } catch (_) {
      if (mounted) {
        setState(() {
          _packages = _mockPackages;
          _isLoadingPackages = false;
        });
      }
    }
  }

  Future<void> _loadTransactions() async {
    setState(() => _isLoadingTransactions = true);
    try {
      final txns = await ApiService.instance.getCoinTransactions();
      if (mounted) {
        setState(() {
          _transactions = txns;
          _isLoadingTransactions = false;
        });
      }
    } catch (_) {
      if (mounted) setState(() => _isLoadingTransactions = false);
    }
  }

  Future<void> _loadGifts() async {
    try {
      final gifts = await ApiService.instance.getGifts();
      if (mounted && gifts.isNotEmpty) {
        setState(() => _gifts = gifts);
      } else if (mounted) {
        setState(() => _gifts = _mockGifts);
      }
    } catch (_) {
      if (mounted) setState(() => _gifts = _mockGifts);
    }
  }

  Future<void> _purchasePackage(Map<String, dynamic> pkg) async {
    if (_isPurchasing) return;
    HapticFeedback.mediumImpact();
    setState(() => _isPurchasing = true);
    try {
      await ApiService.instance.purchaseCoins(pkg['id'].toString());
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              '${pkg['coins']} coins added to your wallet!',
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
    } catch (_) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(
              'Purchase failed. Please try again.',
              style: GoogleFonts.manrope(color: Colors.white),
            ),
            backgroundColor: AppTheme.error,
            behavior: SnackBarBehavior.floating,
            shape: RoundedRectangleBorder(
              borderRadius: BorderRadius.circular(10),
            ),
          ),
        );
      }
    } finally {
      if (mounted) setState(() => _isPurchasing = false);
    }
  }

  String _formatCoins(dynamic coins) {
    final n = (coins as num?)?.toInt() ?? 0;
    if (n >= 1000) return '${(n / 1000).toStringAsFixed(1)}K';
    return n.toString();
  }

  @override
  Widget build(BuildContext context) {
    if (!AuthService().isLoggedIn) {
      return Scaffold(
        backgroundColor: AppTheme.background,
        appBar: AppBar(
          title: Text(
            'Coins & Gifts',
            style: GoogleFonts.manrope(
              fontWeight: FontWeight.w700,
              color: Colors.white,
            ),
          ),
          backgroundColor: AppTheme.background,
          leading: IconButton(
            icon: const Icon(
              Icons.arrow_back_ios_new_rounded,
              color: Colors.white,
              size: 18,
            ),
            onPressed: () => Navigator.pop(context),
          ),
        ),
        body: Center(
          child: Padding(
            padding: const EdgeInsets.all(32),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                const Icon(
                  Icons.monetization_on_outlined,
                  color: AppTheme.gold,
                  size: 64,
                ),
                const SizedBox(height: 16),
                Text(
                  'Sign in to use Coins',
                  style: GoogleFonts.manrope(
                    fontSize: 20,
                    fontWeight: FontWeight.w700,
                    color: Colors.white,
                  ),
                ),
                const SizedBox(height: 8),
                Text(
                  'Buy coins and send gifts to your favorite creators',
                  style: GoogleFonts.manrope(
                    fontSize: 14,
                    color: AppTheme.textSecondary,
                  ),
                  textAlign: TextAlign.center,
                ),
                const SizedBox(height: 24),
                GestureDetector(
                  onTap: () => Navigator.push(
                    context,
                    MaterialPageRoute(builder: (_) => const LoginScreen()),
                  ),
                  child: Container(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 32,
                      vertical: 14,
                    ),
                    decoration: BoxDecoration(
                      gradient: AppTheme.primaryGradient,
                      borderRadius: BorderRadius.circular(25),
                    ),
                    child: Text(
                      'Sign In',
                      style: GoogleFonts.manrope(
                        fontSize: 15,
                        fontWeight: FontWeight.w700,
                        color: Colors.white,
                      ),
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
      );
    }

    final coinsBalance = 0;

    return Scaffold(
      backgroundColor: AppTheme.background,
      body: SafeArea(
        bottom: false,
        child: Column(
          children: [
            Container(
              padding: const EdgeInsets.fromLTRB(16, 16, 16, 0),
              child: Column(
                children: [
                  Row(
                    children: [
                      IconButton(
                        icon: const Icon(
                          Icons.arrow_back_ios_new_rounded,
                          color: Colors.white,
                          size: 18,
                        ),
                        onPressed: () => Navigator.pop(context),
                        padding: EdgeInsets.zero,
                        constraints: const BoxConstraints(),
                      ),
                      const SizedBox(width: 8),
                      Text(
                        'Coins & Gifts',
                        style: GoogleFonts.manrope(
                          fontSize: 20,
                          fontWeight: FontWeight.w800,
                          color: Colors.white,
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 16),
                  Container(
                    width: double.infinity,
                    padding: const EdgeInsets.all(20),
                    decoration: BoxDecoration(
                      gradient: const LinearGradient(
                        colors: [Color(0xFF1A1A2E), Color(0xFF16213E)],
                        begin: Alignment.topLeft,
                        end: Alignment.bottomRight,
                      ),
                      borderRadius: BorderRadius.circular(20),
                      border: Border.all(
                        color: AppTheme.gold.withAlpha(60),
                        width: 1,
                      ),
                    ),
                    child: Row(
                      children: [
                        Container(
                          width: 52,
                          height: 52,
                          decoration: BoxDecoration(
                            color: AppTheme.gold.withAlpha(30),
                            shape: BoxShape.circle,
                          ),
                          child: const Icon(
                            Icons.monetization_on_rounded,
                            color: AppTheme.gold,
                            size: 28,
                          ),
                        ),
                        const SizedBox(width: 16),
                        Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              'Your Balance',
                              style: GoogleFonts.manrope(
                                fontSize: 12,
                                color: AppTheme.textSecondary,
                              ),
                            ),
                            Text(
                              '$coinsBalance Coins',
                              style: GoogleFonts.manrope(
                                fontSize: 24,
                                fontWeight: FontWeight.w800,
                                color: AppTheme.gold,
                              ),
                            ),
                          ],
                        ),
                        const Spacer(),
                        Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 16,
                            vertical: 8,
                          ),
                          decoration: BoxDecoration(
                            gradient: const LinearGradient(
                              colors: [AppTheme.gold, Color(0xFFFF8C00)],
                            ),
                            borderRadius: BorderRadius.circular(20),
                          ),
                          child: Text(
                            'Top Up',
                            style: GoogleFonts.manrope(
                              fontSize: 13,
                              fontWeight: FontWeight.w700,
                              color: Colors.white,
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 12),
                ],
              ),
            ),
            TabBar(
              controller: _tabController,
              indicatorColor: AppTheme.primary,
              labelColor: Colors.white,
              unselectedLabelColor: AppTheme.textMuted,
              labelStyle: GoogleFonts.manrope(
                fontSize: 13,
                fontWeight: FontWeight.w600,
              ),
              tabs: const [
                Tab(text: 'Buy Coins'),
                Tab(text: 'History'),
                Tab(text: 'Gifts'),
              ],
            ),
            Expanded(
              child: TabBarView(
                controller: _tabController,
                children: [
                  _isLoadingPackages
                      ? const Center(
                          child: CircularProgressIndicator(
                            color: AppTheme.primary,
                          ),
                        )
                      : BuyCoinsTab(
                          packages: _packages,
                          onPurchase: _purchasePackage,
                          isPurchasing: _isPurchasing,
                          formatCoins: _formatCoins,
                        ),
                  _isLoadingTransactions
                      ? const Center(
                          child: CircularProgressIndicator(
                            color: AppTheme.primary,
                          ),
                        )
                      : TransactionsTab(transactions: _transactions),
                  GiftsTab(gifts: _gifts, formatCoins: _formatCoins),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
