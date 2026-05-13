import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../../theme/app_theme.dart';

class AdminUsersTab extends StatelessWidget {
  final List<Map<String, dynamic>> users;
  final bool isLoading;
  final TextEditingController searchController;
  final VoidCallback onSearch;
  final Function(String) onBan;
  final Function(String) onUnban;
  final Function(String, bool) onVerify;

  const AdminUsersTab({
    super.key,
    required this.users,
    required this.isLoading,
    required this.searchController,
    required this.onSearch,
    required this.onBan,
    required this.onUnban,
    required this.onVerify,
  });

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.all(16),
          child: Row(
            children: [
              Expanded(
                child: Container(
                  height: 40,
                  decoration: BoxDecoration(
                    color: AppTheme.surfaceVariant,
                    borderRadius: BorderRadius.circular(10),
                  ),
                  child: TextField(
                    controller: searchController,
                    style: GoogleFonts.manrope(
                      fontSize: 13,
                      color: Colors.white,
                    ),
                    onSubmitted: (_) => onSearch(),
                    decoration: InputDecoration(
                      hintText: 'Search users...',
                      hintStyle: GoogleFonts.manrope(
                        fontSize: 13,
                        color: AppTheme.textMuted,
                      ),
                      prefixIcon: const Icon(
                        Icons.search_rounded,
                        color: AppTheme.textMuted,
                        size: 18,
                      ),
                      border: InputBorder.none,
                      enabledBorder: InputBorder.none,
                      focusedBorder: InputBorder.none,
                      contentPadding: const EdgeInsets.symmetric(vertical: 10),
                    ),
                  ),
                ),
              ),
              const SizedBox(width: 8),
              GestureDetector(
                onTap: onSearch,
                child: Container(
                  height: 40,
                  padding: const EdgeInsets.symmetric(horizontal: 14),
                  decoration: BoxDecoration(
                    gradient: AppTheme.primaryGradient,
                    borderRadius: BorderRadius.circular(10),
                  ),
                  child: const Center(
                    child: Icon(
                      Icons.search_rounded,
                      color: Colors.white,
                      size: 18,
                    ),
                  ),
                ),
              ),
            ],
          ),
        ),
        Expanded(
          child: isLoading
              ? const Center(
                  child: CircularProgressIndicator(color: AppTheme.primary),
                )
              : users.isEmpty
              ? Center(
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      const Icon(
                        Icons.people_outline_rounded,
                        color: AppTheme.textMuted,
                        size: 48,
                      ),
                      const SizedBox(height: 12),
                      Text(
                        'No users found',
                        style: GoogleFonts.manrope(
                          fontSize: 15,
                          color: AppTheme.textSecondary,
                        ),
                      ),
                      const SizedBox(height: 8),
                      GestureDetector(
                        onTap: onSearch,
                        child: Text(
                          'Load users',
                          style: GoogleFonts.manrope(
                            fontSize: 13,
                            color: AppTheme.primary,
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                      ),
                    ],
                  ),
                )
              : ListView.builder(
                  padding: const EdgeInsets.symmetric(horizontal: 16),
                  itemCount: users.length,
                  itemBuilder: (ctx, i) {
                    final user = users[i];
                    final isBanned = user['is_banned'] as bool? ?? false;
                    final isVerified = user['is_verified'] as bool? ?? false;
                    return Container(
                      margin: const EdgeInsets.only(bottom: 8),
                      padding: const EdgeInsets.all(12),
                      decoration: BoxDecoration(
                        color: AppTheme.surfaceVariant,
                        borderRadius: BorderRadius.circular(12),
                      ),
                      child: Row(
                        children: [
                          CircleAvatar(
                            radius: 20,
                            backgroundColor: AppTheme.muted,
                            backgroundImage: user['profile_pic'] != null
                                ? NetworkImage(user['profile_pic'].toString())
                                : null,
                            child: user['profile_pic'] == null
                                ? Text(
                                    (user['username']?.toString().isNotEmpty ==
                                            true)
                                        ? user['username']
                                              .toString()[0]
                                              .toUpperCase()
                                        : '?',
                                    style: GoogleFonts.manrope(
                                      color: Colors.white,
                                      fontWeight: FontWeight.w700,
                                    ),
                                  )
                                : null,
                          ),
                          const SizedBox(width: 10),
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Row(
                                  children: [
                                    Text(
                                      '@${user['username'] ?? ''}',
                                      style: GoogleFonts.manrope(
                                        fontSize: 13,
                                        fontWeight: FontWeight.w600,
                                        color: Colors.white,
                                      ),
                                      overflow: TextOverflow.ellipsis,
                                    ),
                                    if (isVerified) ...[
                                      const SizedBox(width: 4),
                                      const Icon(
                                        Icons.verified_rounded,
                                        color: AppTheme.blueAccent,
                                        size: 12,
                                      ),
                                    ],
                                    if (isBanned) ...[
                                      const SizedBox(width: 4),
                                      Container(
                                        padding: const EdgeInsets.symmetric(
                                          horizontal: 6,
                                          vertical: 1,
                                        ),
                                        decoration: BoxDecoration(
                                          color: AppTheme.error.withAlpha(30),
                                          borderRadius: BorderRadius.circular(
                                            6,
                                          ),
                                        ),
                                        child: Text(
                                          'BANNED',
                                          style: GoogleFonts.manrope(
                                            fontSize: 8,
                                            color: AppTheme.error,
                                            fontWeight: FontWeight.w700,
                                          ),
                                        ),
                                      ),
                                    ],
                                  ],
                                ),
                                Text(
                                  user['email']?.toString() ?? '',
                                  style: GoogleFonts.manrope(
                                    fontSize: 11,
                                    color: AppTheme.textMuted,
                                  ),
                                  overflow: TextOverflow.ellipsis,
                                ),
                              ],
                            ),
                          ),
                          PopupMenuButton<String>(
                            icon: const Icon(
                              Icons.more_vert_rounded,
                              color: AppTheme.textMuted,
                              size: 18,
                            ),
                            color: AppTheme.surfaceElevated,
                            onSelected: (action) {
                              final id = user['id'].toString();
                              if (action == 'ban') onBan(id);
                              if (action == 'unban') onUnban(id);
                              if (action == 'verify') onVerify(id, !isVerified);
                            },
                            itemBuilder: (_) => [
                              if (!isBanned)
                                PopupMenuItem(
                                  value: 'ban',
                                  child: Row(
                                    children: [
                                      const Icon(
                                        Icons.block_rounded,
                                        color: AppTheme.error,
                                        size: 16,
                                      ),
                                      const SizedBox(width: 8),
                                      Text(
                                        'Ban User',
                                        style: GoogleFonts.manrope(
                                          color: AppTheme.error,
                                          fontSize: 13,
                                        ),
                                      ),
                                    ],
                                  ),
                                ),
                              if (isBanned)
                                PopupMenuItem(
                                  value: 'unban',
                                  child: Row(
                                    children: [
                                      const Icon(
                                        Icons.check_circle_outline_rounded,
                                        color: AppTheme.success,
                                        size: 16,
                                      ),
                                      const SizedBox(width: 8),
                                      Text(
                                        'Unban User',
                                        style: GoogleFonts.manrope(
                                          color: AppTheme.success,
                                          fontSize: 13,
                                        ),
                                      ),
                                    ],
                                  ),
                                ),
                              PopupMenuItem(
                                value: 'verify',
                                child: Row(
                                  children: [
                                    Icon(
                                      isVerified
                                          ? Icons.help_outline
                                          : Icons.verified_rounded,
                                      color: AppTheme.blueAccent,
                                      size: 16,
                                    ),
                                    const SizedBox(width: 8),
                                    Text(
                                      isVerified
                                          ? 'Remove Verify'
                                          : 'Verify User',
                                      style: GoogleFonts.manrope(
                                        color: AppTheme.blueAccent,
                                        fontSize: 13,
                                      ),
                                    ),
                                  ],
                                ),
                              ),
                            ],
                          ),
                        ],
                      ),
                    );
                  },
                ),
        ),
      ],
    );
  }
}
