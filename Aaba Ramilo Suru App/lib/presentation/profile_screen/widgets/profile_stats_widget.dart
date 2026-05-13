import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../../theme/app_theme.dart';
import '../../../models/user_model.dart';

class ProfileStatsWidget extends StatelessWidget {
  final UserModel? user;
  final Map<String, dynamic>? mockProfile;

  const ProfileStatsWidget({super.key, this.user, this.mockProfile});

  String _formatCount(int count) {
    if (count >= 1000000) return '${(count / 1000000).toStringAsFixed(1)}M';
    if (count >= 1000) return '${(count / 1000).toStringAsFixed(1)}K';
    return count.toString();
  }

  @override
  Widget build(BuildContext context) {
    final following =
        user?.followingCount ?? (mockProfile?['followingCount'] as int?) ?? 0;
    final followers =
        user?.followersCount ?? (mockProfile?['followersCount'] as int?) ?? 0;
    final likes = user?.likesCount ?? (mockProfile?['likesCount'] as int?) ?? 0;

    return Row(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        _StatItem(value: _formatCount(following), label: 'Following'),
        _Divider(),
        _StatItem(value: _formatCount(followers), label: 'Followers'),
        _Divider(),
        _StatItem(value: _formatCount(likes), label: 'Likes'),
      ],
    );
  }
}

class _StatItem extends StatelessWidget {
  final String value;
  final String label;

  const _StatItem({required this.value, required this.label});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 20),
      child: Column(
        children: [
          Text(
            value,
            style: GoogleFonts.manrope(
              fontSize: 20,
              fontWeight: FontWeight.w800,
              color: Colors.white,
            ),
          ),
          const SizedBox(height: 2),
          Text(
            label,
            style: GoogleFonts.manrope(
              fontSize: 12,
              color: AppTheme.textSecondary,
            ),
          ),
        ],
      ),
    );
  }
}

class _Divider extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Container(width: 1, height: 32, color: AppTheme.surfaceVariant);
  }
}
