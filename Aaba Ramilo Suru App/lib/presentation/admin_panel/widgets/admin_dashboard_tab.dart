import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:fl_chart/fl_chart.dart';
import '../../../theme/app_theme.dart';

class AdminDashboardTab extends StatelessWidget {
  final Map<String, dynamic> data;
  final bool isLoading;
  final String Function(dynamic) formatNumber;

  const AdminDashboardTab({
    super.key,
    required this.data,
    required this.isLoading,
    required this.formatNumber,
  });

  @override
  Widget build(BuildContext context) {
    if (isLoading) {
      return const Center(
        child: CircularProgressIndicator(color: AppTheme.primary),
      );
    }

    final stats = [
      {
        'label': 'Total Users',
        'value': formatNumber(data['total_users']),
        'icon': Icons.people_rounded,
        'color': AppTheme.blueAccent,
      },
      {
        'label': 'Total Videos',
        'value': formatNumber(data['total_videos']),
        'icon': Icons.video_library_rounded,
        'color': AppTheme.primary,
      },
      {
        'label': 'Total Views',
        'value': formatNumber(data['total_views']),
        'icon': Icons.visibility_rounded,
        'color': AppTheme.success,
      },
      {
        'label': 'Pending Reports',
        'value': formatNumber(data['pending_reports']),
        'icon': Icons.flag_rounded,
        'color': AppTheme.warning,
      },
      {
        'label': 'New Users Today',
        'value': formatNumber(data['new_users_today']),
        'icon': Icons.person_add_rounded,
        'color': AppTheme.pinkAccent,
      },
      {
        'label': 'Videos Today',
        'value': formatNumber(data['videos_today']),
        'icon': Icons.upload_rounded,
        'color': AppTheme.gold,
      },
    ];

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        GridView.builder(
          shrinkWrap: true,
          physics: const NeverScrollableScrollPhysics(),
          gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
            crossAxisCount: 2,
            crossAxisSpacing: 12,
            mainAxisSpacing: 12,
            childAspectRatio: 1.4,
          ),
          itemCount: stats.length,
          itemBuilder: (ctx, i) {
            final stat = stats[i];
            final color = stat['color'] as Color;
            return Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                color: AppTheme.surfaceVariant,
                borderRadius: BorderRadius.circular(16),
                border: Border.all(color: color.withAlpha(40), width: 1),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Container(
                    width: 36,
                    height: 36,
                    decoration: BoxDecoration(
                      color: color.withAlpha(30),
                      borderRadius: BorderRadius.circular(10),
                    ),
                    child: Icon(
                      stat['icon'] as IconData,
                      color: color,
                      size: 18,
                    ),
                  ),
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        stat['value'] as String,
                        style: GoogleFonts.manrope(
                          fontSize: 20,
                          fontWeight: FontWeight.w800,
                          color: Colors.white,
                        ),
                      ),
                      Text(
                        stat['label'] as String,
                        style: GoogleFonts.manrope(
                          fontSize: 11,
                          color: AppTheme.textSecondary,
                        ),
                        overflow: TextOverflow.ellipsis,
                      ),
                    ],
                  ),
                ],
              ),
            );
          },
        ),
        const SizedBox(height: 20),
        Text(
          'User Growth (7 days)',
          style: GoogleFonts.manrope(
            fontSize: 15,
            fontWeight: FontWeight.w700,
            color: Colors.white,
          ),
        ),
        const SizedBox(height: 12),
        Container(
          height: 160,
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: AppTheme.surfaceVariant,
            borderRadius: BorderRadius.circular(16),
          ),
          child: LineChart(
            LineChartData(
              gridData: const FlGridData(show: false),
              titlesData: const FlTitlesData(show: false),
              borderData: FlBorderData(show: false),
              lineBarsData: [
                LineChartBarData(
                  spots: const [
                    FlSpot(0, 80),
                    FlSpot(1, 95),
                    FlSpot(2, 88),
                    FlSpot(3, 120),
                    FlSpot(4, 105),
                    FlSpot(5, 130),
                    FlSpot(6, 142),
                  ],
                  isCurved: true,
                  gradient: const LinearGradient(
                    colors: [AppTheme.primary, AppTheme.blueAccent],
                  ),
                  barWidth: 3,
                  dotData: const FlDotData(show: false),
                  belowBarData: BarAreaData(
                    show: true,
                    gradient: LinearGradient(
                      colors: [
                        AppTheme.primary.withAlpha(60),
                        AppTheme.primary.withAlpha(0),
                      ],
                      begin: Alignment.topCenter,
                      end: Alignment.bottomCenter,
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 80),
      ],
    );
  }
}
