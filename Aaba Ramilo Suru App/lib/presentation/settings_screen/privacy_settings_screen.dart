import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../theme/app_theme.dart';

class PrivacySettingsScreen extends StatefulWidget {
  const PrivacySettingsScreen({super.key});

  @override
  State<PrivacySettingsScreen> createState() => _PrivacySettingsScreenState();
}

class _PrivacySettingsScreenState extends State<PrivacySettingsScreen> {
  bool _privateAccount = false;
  bool _allowDuets = true;
  bool _allowDownloads = true;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppTheme.background,
      body: SafeArea(
        child: Column(
          children: [
            // Top bar
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
              child: Stack(
                alignment: Alignment.center,
                children: [
                  Align(
                    alignment: Alignment.centerLeft,
                    child: GestureDetector(
                      onTap: () => Navigator.of(context).pop(),
                      child: Container(
                        width: 38,
                        height: 38,
                        decoration: BoxDecoration(
                          color: AppTheme.surfaceVariant,
                          shape: BoxShape.circle,
                        ),
                        child: const Icon(
                          Icons.arrow_back_ios_new_rounded,
                          color: Colors.white,
                          size: 16,
                        ),
                      ),
                    ),
                  ),
                  Text(
                    'Privacy',
                    style: GoogleFonts.manrope(
                      fontSize: 18,
                      fontWeight: FontWeight.w700,
                      color: Colors.white,
                    ),
                  ),
                ],
              ),
            ),
            Expanded(
              child: SingleChildScrollView(
                physics: const BouncingScrollPhysics(),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const SizedBox(height: 8),
                    // ACCOUNT PRIVACY
                    Padding(
                      padding: const EdgeInsets.symmetric(horizontal: 16),
                      child: Text(
                        'ACCOUNT PRIVACY',
                        style: GoogleFonts.manrope(
                          fontSize: 11,
                          fontWeight: FontWeight.w700,
                          color: AppTheme.textSecondary,
                          letterSpacing: 1.2,
                        ),
                      ),
                    ),
                    const SizedBox(height: 10),
                    Padding(
                      padding: const EdgeInsets.symmetric(horizontal: 16),
                      child: Container(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 16,
                          vertical: 14,
                        ),
                        decoration: BoxDecoration(
                          color: AppTheme.surfaceVariant,
                          borderRadius: BorderRadius.circular(14),
                        ),
                        child: Row(
                          children: [
                            Container(
                              width: 38,
                              height: 38,
                              decoration: BoxDecoration(
                                color: AppTheme.surface,
                                shape: BoxShape.circle,
                              ),
                              child: const Icon(
                                Icons.lock_outline_rounded,
                                color: AppTheme.textSecondary,
                                size: 20,
                              ),
                            ),
                            const SizedBox(width: 14),
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(
                                    'Private Account',
                                    style: GoogleFonts.manrope(
                                      fontSize: 15,
                                      fontWeight: FontWeight.w600,
                                      color: Colors.white,
                                    ),
                                  ),
                                  Text(
                                    'Only approved followers can see your videos',
                                    style: GoogleFonts.manrope(
                                      fontSize: 12,
                                      color: AppTheme.textSecondary,
                                    ),
                                  ),
                                ],
                              ),
                            ),
                            Switch(
                              value: _privateAccount,
                              onChanged: (v) =>
                                  setState(() => _privateAccount = v),
                              activeThumbColor: Colors.white,
                              activeTrackColor: AppTheme.textSecondary,
                              inactiveThumbColor: Colors.white,
                              inactiveTrackColor: AppTheme.muted,
                            ),
                          ],
                        ),
                      ),
                    ),
                    const SizedBox(height: 24),
                    // INTERACTIONS
                    Padding(
                      padding: const EdgeInsets.symmetric(horizontal: 16),
                      child: Text(
                        'INTERACTIONS',
                        style: GoogleFonts.manrope(
                          fontSize: 11,
                          fontWeight: FontWeight.w700,
                          color: AppTheme.textSecondary,
                          letterSpacing: 1.2,
                        ),
                      ),
                    ),
                    const SizedBox(height: 10),
                    Padding(
                      padding: const EdgeInsets.symmetric(horizontal: 16),
                      child: Column(
                        children: [
                          _InteractionRow(
                            icon: Icons.comment_outlined,
                            iconColor: AppTheme.primary,
                            title: 'Who can comment',
                            trailing: Text(
                              'Everyone',
                              style: GoogleFonts.manrope(
                                fontSize: 14,
                                color: AppTheme.textSecondary,
                              ),
                            ),
                            onTap: () {},
                          ),
                          const SizedBox(height: 8),
                          _InteractionRow(
                            icon: Icons.mail_outline_rounded,
                            iconColor: AppTheme.primary,
                            title: 'Who can message',
                            trailing: Text(
                              'Friends',
                              style: GoogleFonts.manrope(
                                fontSize: 14,
                                color: AppTheme.textSecondary,
                              ),
                            ),
                            onTap: () {},
                          ),
                          const SizedBox(height: 8),
                          _InteractionRow(
                            icon: Icons.group_outlined,
                            iconColor: AppTheme.textSecondary,
                            title: 'Allow Duets',
                            trailing: Switch(
                              value: _allowDuets,
                              onChanged: (v) => setState(() => _allowDuets = v),
                              activeThumbColor: Colors.white,
                              activeTrackColor: const Color(0xFF9B59B6),
                              inactiveThumbColor: Colors.white,
                              inactiveTrackColor: AppTheme.muted,
                            ),
                            onTap: null,
                          ),
                          const SizedBox(height: 8),
                          _InteractionRow(
                            icon: Icons.download_outlined,
                            iconColor: AppTheme.textSecondary,
                            title: 'Allow Downloads',
                            trailing: Switch(
                              value: _allowDownloads,
                              onChanged: (v) =>
                                  setState(() => _allowDownloads = v),
                              activeThumbColor: Colors.white,
                              activeTrackColor: AppTheme.success,
                              inactiveThumbColor: Colors.white,
                              inactiveTrackColor: AppTheme.muted,
                            ),
                            onTap: null,
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(height: 100),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _InteractionRow extends StatelessWidget {
  final IconData icon;
  final Color iconColor;
  final String title;
  final Widget trailing;
  final VoidCallback? onTap;

  const _InteractionRow({
    required this.icon,
    required this.iconColor,
    required this.title,
    required this.trailing,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
        decoration: BoxDecoration(
          color: AppTheme.surfaceVariant,
          borderRadius: BorderRadius.circular(14),
        ),
        child: Row(
          children: [
            Container(
              width: 36,
              height: 36,
              decoration: BoxDecoration(
                color: iconColor.withAlpha(25),
                shape: BoxShape.circle,
              ),
              child: Icon(icon, color: iconColor, size: 18),
            ),
            const SizedBox(width: 14),
            Expanded(
              child: Text(
                title,
                style: GoogleFonts.manrope(
                  fontSize: 15,
                  fontWeight: FontWeight.w600,
                  color: Colors.white,
                ),
              ),
            ),
            trailing,
          ],
        ),
      ),
    );
  }
}
