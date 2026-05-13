import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../services/auth_service.dart';
import '../../theme/app_theme.dart';
import '../admin_panel/admin_panel_screen.dart';
import '../auth/login_screen.dart';
import '../coins_screen/coins_screen.dart';
import './widgets/settings_widgets.dart';

class SettingsScreen extends StatelessWidget {
  const SettingsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final user = AuthService().currentUser;
    final isAdmin = user != null && user.isAdmin;

    return Scaffold(
      backgroundColor: AppTheme.background,
      appBar: AppBar(
        backgroundColor: AppTheme.background,
        title: Text(
          'Settings',
          style: GoogleFonts.manrope(
            fontSize: 18,
            fontWeight: FontWeight.w700,
            color: Colors.white,
          ),
        ),
        leading: IconButton(
          icon: const Icon(
            Icons.arrow_back_ios_new_rounded,
            color: Colors.white,
            size: 18,
          ),
          onPressed: () => Navigator.pop(context),
        ),
      ),
      body: ListView(
        children: [
          const SettingsSectionHeader('Account'),
          SettingsTile(
            icon: Icons.person_outline_rounded,
            label: 'Account settings',
            onTap: () => Navigator.push(
              context,
              MaterialPageRoute(
                builder: (_) => const InlineAccountSettingsScreen(),
              ),
            ),
          ),
          SettingsTile(
            icon: Icons.lock_outline_rounded,
            label: 'Privacy settings',
            onTap: () {},
          ),
          SettingsTile(
            icon: Icons.security_rounded,
            label: 'Security',
            onTap: () {},
          ),
          const SettingsSectionHeader('Wallet'),
          SettingsTile(
            icon: Icons.monetization_on_outlined,
            label: 'Coins & Gifts',
            onTap: () => Navigator.push(
              context,
              MaterialPageRoute(builder: (_) => const CoinsScreen()),
            ),
          ),
          const SettingsSectionHeader('Content & Display'),
          SettingsTile(
            icon: Icons.notifications_outlined,
            label: 'Notifications',
            onTap: () {},
          ),
          SettingsTile(
            icon: Icons.video_settings_rounded,
            label: 'Content preferences',
            onTap: () {},
          ),
          const SettingsSectionHeader('Support'),
          SettingsTile(
            icon: Icons.help_outline_rounded,
            label: 'Help & Support',
            onTap: () {},
          ),
          SettingsTile(
            icon: Icons.info_outline_rounded,
            label: 'About ARS Nepal',
            onTap: () {},
          ),
          if (isAdmin) ...[
            const SettingsSectionHeader('Administration'),
            SettingsTile(
              icon: Icons.admin_panel_settings_rounded,
              label: 'Admin Panel',
              onTap: () => Navigator.push(
                context,
                MaterialPageRoute(builder: (_) => const AdminPanelScreen()),
              ),
            ),
          ],
          const SizedBox(height: 16),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16),
            child: GestureDetector(
              onTap: () async {
                await AuthService().logout();
                if (context.mounted) {
                  Navigator.pushAndRemoveUntil(
                    context,
                    MaterialPageRoute(builder: (_) => const LoginScreen()),
                    (route) => false,
                  );
                }
              },
              child: Container(
                height: 50,
                decoration: BoxDecoration(
                  color: AppTheme.error.withAlpha(20),
                  borderRadius: BorderRadius.circular(14),
                  border: Border.all(color: AppTheme.error.withAlpha(60)),
                ),
                child: Center(
                  child: Text(
                    'Log Out',
                    style: GoogleFonts.manrope(
                      fontSize: 16,
                      fontWeight: FontWeight.w700,
                      color: AppTheme.error,
                    ),
                  ),
                ),
              ),
            ),
          ),
          const SizedBox(height: 16),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 16),
            child: GestureDetector(
              onTap: () => _showDeleteAccountDialog(context),
              child: Container(
                height: 50,
                decoration: BoxDecoration(
                  color: Colors.transparent,
                  borderRadius: BorderRadius.circular(14),
                ),
                child: Center(
                  child: Text(
                    'Delete Account',
                    style: GoogleFonts.manrope(
                      fontSize: 14,
                      color: AppTheme.textMuted,
                    ),
                  ),
                ),
              ),
            ),
          ),
          const SizedBox(height: 40),
        ],
      ),
    );
  }

  void _showDeleteAccountDialog(BuildContext context) {
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        backgroundColor: AppTheme.surface,
        title: Text(
          'Delete Account',
          style: GoogleFonts.manrope(
            color: Colors.white,
            fontWeight: FontWeight.w700,
          ),
        ),
        content: Text(
          'Are you sure you want to delete your account? This action cannot be undone.',
          style: GoogleFonts.manrope(color: AppTheme.textSecondary),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx),
            child: Text(
              'Cancel',
              style: GoogleFonts.manrope(color: AppTheme.textSecondary),
            ),
          ),
          TextButton(
            onPressed: () => Navigator.pop(ctx),
            child: Text(
              'Delete',
              style: GoogleFonts.manrope(
                color: AppTheme.error,
                fontWeight: FontWeight.w700,
              ),
            ),
          ),
        ],
      ),
    );
  }
}
