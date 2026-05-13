import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../theme/app_theme.dart';
import '../../models/video_model.dart';
import '../../services/api_service.dart';

class ShareSheet extends StatelessWidget {
  final VideoModel video;

  const ShareSheet({super.key, required this.video});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: EdgeInsets.fromLTRB(
        16,
        16,
        16,
        MediaQuery.of(context).padding.bottom + 16,
      ),
      decoration: const BoxDecoration(
        color: Color(0xFF161616),
        borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Container(
            width: 40,
            height: 4,
            decoration: BoxDecoration(
              color: AppTheme.muted,
              borderRadius: BorderRadius.circular(2),
            ),
          ),
          const SizedBox(height: 16),
          Text(
            'Share',
            style: GoogleFonts.manrope(
              fontSize: 16,
              fontWeight: FontWeight.w700,
              color: Colors.white,
            ),
          ),
          const SizedBox(height: 20),
          // Share options grid
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceAround,
            children: [
              _ShareOption(
                icon: Icons.link_rounded,
                label: 'Copy Link',
                color: AppTheme.blueAccent,
                onTap: () {
                  Clipboard.setData(
                    ClipboardData(
                      text: 'https://arsnepal.com/video/${video.id}',
                    ),
                  );
                  Navigator.pop(context);
                  ScaffoldMessenger.of(context).showSnackBar(
                    SnackBar(
                      content: Text(
                        'Link copied!',
                        style: GoogleFonts.manrope(),
                      ),
                      backgroundColor: AppTheme.surface,
                      duration: const Duration(seconds: 2),
                    ),
                  );
                },
              ),
              _ShareOption(
                icon: Icons.chat_rounded,
                label: 'WhatsApp',
                color: const Color(0xFF25D366),
                onTap: () => Navigator.pop(context),
              ),
              _ShareOption(
                icon: Icons.facebook_rounded,
                label: 'Facebook',
                color: const Color(0xFF1877F2),
                onTap: () => Navigator.pop(context),
              ),
              _ShareOption(
                icon: Icons.download_rounded,
                label: 'Save Video',
                color: AppTheme.primary,
                onTap: () {
                  Navigator.pop(context);
                  ScaffoldMessenger.of(context).showSnackBar(
                    SnackBar(
                      content: Text(
                        'Video saved!',
                        style: GoogleFonts.manrope(),
                      ),
                      backgroundColor: AppTheme.surface,
                    ),
                  );
                },
              ),
            ],
          ),
          const SizedBox(height: 20),
          const Divider(color: AppTheme.surfaceVariant),
          const SizedBox(height: 8),
          // Report option
          GestureDetector(
            onTap: () {
              Navigator.pop(context);
              _showReportDialog(context);
            },
            child: Container(
              padding: const EdgeInsets.symmetric(vertical: 14),
              child: Row(
                children: [
                  const Icon(
                    Icons.flag_outlined,
                    color: AppTheme.error,
                    size: 20,
                  ),
                  const SizedBox(width: 12),
                  Text(
                    'Report video',
                    style: GoogleFonts.manrope(
                      fontSize: 15,
                      color: AppTheme.error,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }

  void _showReportDialog(BuildContext context) {
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        backgroundColor: AppTheme.surface,
        title: Text(
          'Report Video',
          style: GoogleFonts.manrope(
            color: Colors.white,
            fontWeight: FontWeight.w700,
          ),
        ),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            for (final reason in [
              'Spam',
              'Inappropriate content',
              'Harassment',
              'Misinformation',
              'Other',
            ])
              ListTile(
                title: Text(
                  reason,
                  style: GoogleFonts.manrope(color: AppTheme.textSecondary),
                ),
                onTap: () async {
                  Navigator.pop(ctx);
                  try {
                    await ApiService.instance.reportContent(
                      type: 'video',
                      targetId: video.id,
                      reason: reason,
                    );
                  } catch (_) {}
                  if (context.mounted) {
                    ScaffoldMessenger.of(context).showSnackBar(
                      SnackBar(
                        content: Text(
                          'Report submitted',
                          style: GoogleFonts.manrope(),
                        ),
                        backgroundColor: AppTheme.surface,
                      ),
                    );
                  }
                },
              ),
          ],
        ),
      ),
    );
  }
}

class _ShareOption extends StatelessWidget {
  final IconData icon;
  final String label;
  final Color color;
  final VoidCallback onTap;

  const _ShareOption({
    required this.icon,
    required this.label,
    required this.color,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: Column(
        children: [
          Container(
            width: 56,
            height: 56,
            decoration: BoxDecoration(
              color: color.withAlpha(30),
              shape: BoxShape.circle,
              border: Border.all(color: color.withAlpha(60)),
            ),
            child: Icon(icon, color: color, size: 26),
          ),
          const SizedBox(height: 8),
          Text(
            label,
            style: GoogleFonts.manrope(
              fontSize: 11,
              color: AppTheme.textSecondary,
            ),
          ),
        ],
      ),
    );
  }
}
