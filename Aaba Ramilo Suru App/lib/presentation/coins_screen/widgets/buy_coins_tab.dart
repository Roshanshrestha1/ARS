import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../../theme/app_theme.dart';

class BuyCoinsTab extends StatelessWidget {
  final List<Map<String, dynamic>> packages;
  final Function(Map<String, dynamic>) onPurchase;
  final bool isPurchasing;
  final String Function(dynamic) formatCoins;

  const BuyCoinsTab({
    super.key,
    required this.packages,
    required this.onPurchase,
    required this.isPurchasing,
    required this.formatCoins,
  });

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Text(
          'Choose a Package',
          style: GoogleFonts.manrope(
            fontSize: 16,
            fontWeight: FontWeight.w700,
            color: Colors.white,
          ),
        ),
        const SizedBox(height: 4),
        Text(
          'Coins can be used to send gifts to creators',
          style: GoogleFonts.manrope(
            fontSize: 13,
            color: AppTheme.textSecondary,
          ),
        ),
        const SizedBox(height: 16),
        ...packages.map((pkg) {
          final isPopular = pkg['is_popular'] as bool? ?? false;
          final bonus = (pkg['bonus'] as num?)?.toInt() ?? 0;
          return Container(
            margin: const EdgeInsets.only(bottom: 12),
            decoration: BoxDecoration(
              color: isPopular
                  ? AppTheme.primary.withAlpha(20)
                  : AppTheme.surfaceVariant,
              borderRadius: BorderRadius.circular(16),
              border: Border.all(
                color: isPopular
                    ? AppTheme.primary.withAlpha(100)
                    : AppTheme.muted.withAlpha(60),
                width: isPopular ? 1.5 : 1,
              ),
            ),
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Row(
                children: [
                  Container(
                    width: 48,
                    height: 48,
                    decoration: BoxDecoration(
                      color: AppTheme.gold.withAlpha(20),
                      shape: BoxShape.circle,
                    ),
                    child: const Icon(
                      Icons.monetization_on_rounded,
                      color: AppTheme.gold,
                      size: 24,
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          children: [
                            Text(
                              pkg['name']?.toString() ?? '',
                              style: GoogleFonts.manrope(
                                fontSize: 14,
                                fontWeight: FontWeight.w700,
                                color: Colors.white,
                              ),
                            ),
                            if (isPopular) ...[
                              const SizedBox(width: 8),
                              Container(
                                padding: const EdgeInsets.symmetric(
                                  horizontal: 8,
                                  vertical: 2,
                                ),
                                decoration: BoxDecoration(
                                  gradient: AppTheme.primaryGradient,
                                  borderRadius: BorderRadius.circular(10),
                                ),
                                child: Text(
                                  'POPULAR',
                                  style: GoogleFonts.manrope(
                                    fontSize: 9,
                                    fontWeight: FontWeight.w700,
                                    color: Colors.white,
                                  ),
                                ),
                              ),
                            ],
                          ],
                        ),
                        const SizedBox(height: 2),
                        Row(
                          children: [
                            Text(
                              '${formatCoins(pkg['coins'])} coins',
                              style: GoogleFonts.manrope(
                                fontSize: 13,
                                color: AppTheme.gold,
                                fontWeight: FontWeight.w600,
                              ),
                            ),
                            if (bonus > 0) ...[
                              const SizedBox(width: 6),
                              Text(
                                '+$bonus bonus',
                                style: GoogleFonts.manrope(
                                  fontSize: 11,
                                  color: AppTheme.success,
                                ),
                              ),
                            ],
                          ],
                        ),
                      ],
                    ),
                  ),
                  GestureDetector(
                    onTap: isPurchasing ? null : () => onPurchase(pkg),
                    child: Container(
                      padding: const EdgeInsets.symmetric(
                        horizontal: 16,
                        vertical: 10,
                      ),
                      decoration: BoxDecoration(
                        gradient: isPurchasing
                            ? null
                            : AppTheme.primaryGradient,
                        color: isPurchasing ? AppTheme.muted : null,
                        borderRadius: BorderRadius.circular(20),
                      ),
                      child: Text(
                        'NPR ${pkg['price']}',
                        style: GoogleFonts.manrope(
                          fontSize: 13,
                          fontWeight: FontWeight.w700,
                          color: Colors.white,
                        ),
                      ),
                    ),
                  ),
                ],
              ),
            ),
          );
        }),
        const SizedBox(height: 16),
        Container(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: AppTheme.surfaceVariant,
            borderRadius: BorderRadius.circular(12),
          ),
          child: Row(
            children: [
              const Icon(
                Icons.info_outline_rounded,
                color: AppTheme.textMuted,
                size: 16,
              ),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  'Coins are non-refundable. Used to send virtual gifts to creators.',
                  style: GoogleFonts.manrope(
                    fontSize: 11,
                    color: AppTheme.textMuted,
                  ),
                ),
              ),
            ],
          ),
        ),
        const SizedBox(height: 80),
      ],
    );
  }
}
