import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../../theme/app_theme.dart';
import '../../../models/user_model.dart';

class ProfileActionButtonsWidget extends StatelessWidget {
  final UserModel? user;
  final bool isOwnProfile;
  final VoidCallback? onFollow;
  final VoidCallback? onEditProfile;

  const ProfileActionButtonsWidget({
    super.key,
    this.user,
    required this.isOwnProfile,
    this.onFollow,
    this.onEditProfile,
  });

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 16),
      child: Row(
        children: [
          if (isOwnProfile) ...[
            Expanded(
              child: GestureDetector(
                onTap: onEditProfile,
                child: Container(
                  height: 40,
                  decoration: BoxDecoration(
                    color: AppTheme.surfaceVariant,
                    borderRadius: BorderRadius.circular(10),
                    border: Border.all(color: AppTheme.muted.withAlpha(80)),
                  ),
                  child: Center(
                    child: Text(
                      'Edit profile',
                      style: GoogleFonts.manrope(
                        fontSize: 14,
                        fontWeight: FontWeight.w700,
                        color: Colors.white,
                      ),
                    ),
                  ),
                ),
              ),
            ),
            const SizedBox(width: 8),
            GestureDetector(
              onTap: () {},
              child: Container(
                width: 40,
                height: 40,
                decoration: BoxDecoration(
                  color: AppTheme.surfaceVariant,
                  borderRadius: BorderRadius.circular(10),
                  border: Border.all(color: AppTheme.muted.withAlpha(80)),
                ),
                child: const Icon(
                  Icons.qr_code_rounded,
                  color: Colors.white,
                  size: 20,
                ),
              ),
            ),
            const SizedBox(width: 8),
            GestureDetector(
              onTap: () {},
              child: Container(
                width: 40,
                height: 40,
                decoration: BoxDecoration(
                  color: AppTheme.surfaceVariant,
                  borderRadius: BorderRadius.circular(10),
                  border: Border.all(color: AppTheme.muted.withAlpha(80)),
                ),
                child: const Icon(
                  Icons.share_rounded,
                  color: Colors.white,
                  size: 20,
                ),
              ),
            ),
          ] else ...[
            Expanded(
              child: GestureDetector(
                onTap: onFollow,
                child: Container(
                  height: 40,
                  decoration: BoxDecoration(
                    gradient: user?.isFollowing == true
                        ? null
                        : AppTheme.primaryGradient,
                    color: user?.isFollowing == true
                        ? AppTheme.surfaceVariant
                        : null,
                    borderRadius: BorderRadius.circular(10),
                    border: user?.isFollowing == true
                        ? Border.all(color: AppTheme.muted.withAlpha(80))
                        : null,
                  ),
                  child: Center(
                    child: Text(
                      user?.isFollowing == true ? 'Following' : 'Follow',
                      style: GoogleFonts.manrope(
                        fontSize: 14,
                        fontWeight: FontWeight.w700,
                        color: Colors.white,
                      ),
                    ),
                  ),
                ),
              ),
            ),
            const SizedBox(width: 8),
            Container(
              width: 40,
              height: 40,
              decoration: BoxDecoration(
                color: AppTheme.surfaceVariant,
                borderRadius: BorderRadius.circular(10),
                border: Border.all(color: AppTheme.muted.withAlpha(80)),
              ),
              child: const Icon(
                Icons.mail_outline_rounded,
                color: Colors.white,
                size: 20,
              ),
            ),
          ],
        ],
      ),
    );
  }
}
