import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:google_fonts/google_fonts.dart';
import '../../theme/app_theme.dart';
import '../../services/auth_service.dart';
import '../../services/api_service.dart';
import '../../routes/app_routes.dart';

class UsernameSetupScreen extends StatefulWidget {
  const UsernameSetupScreen({super.key});

  @override
  State<UsernameSetupScreen> createState() => _UsernameSetupScreenState();
}

class _UsernameSetupScreenState extends State<UsernameSetupScreen> {
  final _usernameController = TextEditingController();
  bool _isLoading = false;
  bool _isChecking = false;
  bool? _isAvailable;
  String? _errorMessage;
  Timer? _debounce;

  final List<String> _suggestions = [];

  static const List<String> _adjectives = [
    'cool',
    'epic',
    'super',
    'mega',
    'ultra',
    'pro',
  ];
  static const List<String> _nouns = [
    'creator',
    'vibes',
    'nepal',
    'star',
    'king',
    'queen',
  ];

  @override
  void initState() {
    super.initState();
    _generateSuggestions();
    _usernameController.addListener(_onUsernameChanged);
  }

  @override
  void dispose() {
    _debounce?.cancel();
    _usernameController.dispose();
    super.dispose();
  }

  void _generateSuggestions() {
    final user = AuthService().currentUser;
    final base = user?.displayName.split(' ').first.toLowerCase() ?? 'user';
    _suggestions.clear();
    _suggestions.add('${base}_nepal');
    _suggestions.add('${base}_${DateTime.now().year}');
    _suggestions.add(
      '${_adjectives[DateTime.now().millisecond % _adjectives.length]}_$base',
    );
    _suggestions.add(
      '${base}_${_nouns[DateTime.now().second % _nouns.length]}',
    );
  }

  void _onUsernameChanged() {
    final val = _usernameController.text.trim();
    if (val.isEmpty) {
      setState(() {
        _isAvailable = null;
        _isChecking = false;
      });
      return;
    }
    if (!_isValidFormat(val)) {
      setState(() {
        _isAvailable = false;
        _isChecking = false;
      });
      return;
    }
    setState(() {
      _isChecking = true;
      _isAvailable = null;
    });
    _debounce?.cancel();
    _debounce = Timer(
      const Duration(milliseconds: 600),
      () => _checkAvailability(val),
    );
  }

  bool _isValidFormat(String username) {
    return RegExp(r'^[a-zA-Z0-9_]{3,20}$').hasMatch(username);
  }

  Future<void> _checkAvailability(String username) async {
    try {
      final available = await ApiService.instance.checkUsername(username);
      if (mounted && _usernameController.text.trim() == username) {
        setState(() {
          _isAvailable = available;
          _isChecking = false;
        });
      }
    } catch (_) {
      if (mounted) {
        setState(() {
          _isChecking = false;
          _isAvailable = null;
        });
      }
    }
  }

  Future<void> _submit() async {
    final username = _usernameController.text.trim();
    if (!_isValidFormat(username)) {
      setState(
        () => _errorMessage =
            'Username must be 3-20 characters, letters, numbers, underscores only',
      );
      return;
    }
    if (_isAvailable == false) {
      setState(() => _errorMessage = 'This username is not available');
      return;
    }
    setState(() {
      _isLoading = true;
      _errorMessage = null;
    });
    HapticFeedback.lightImpact();
    final success = await AuthService().setupUsername(username);
    if (!mounted) return;
    if (success) {
      Navigator.pushReplacementNamed(context, AppRoutes.appShell);
    } else {
      setState(() {
        _isLoading = false;
        _errorMessage = AuthService().error ?? 'Failed to set username';
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppTheme.background,
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.symmetric(horizontal: 24),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const SizedBox(height: 40),
              // Header
              Center(
                child: Container(
                  width: 80,
                  height: 80,
                  decoration: BoxDecoration(
                    gradient: AppTheme.primaryGradient,
                    shape: BoxShape.circle,
                    boxShadow: [
                      BoxShadow(
                        color: AppTheme.primary.withAlpha(80),
                        blurRadius: 24,
                      ),
                    ],
                  ),
                  child: const Icon(
                    Icons.alternate_email_rounded,
                    color: Colors.white,
                    size: 40,
                  ),
                ),
              ),
              const SizedBox(height: 24),
              Center(
                child: Text(
                  'Choose your username',
                  style: GoogleFonts.manrope(
                    fontSize: 26,
                    fontWeight: FontWeight.w800,
                    color: Colors.white,
                  ),
                ),
              ),
              const SizedBox(height: 8),
              Center(
                child: Text(
                  'This is how people will find you on ARS Nepal',
                  style: GoogleFonts.manrope(
                    fontSize: 14,
                    color: AppTheme.textSecondary,
                  ),
                  textAlign: TextAlign.center,
                ),
              ),
              const SizedBox(height: 40),
              // Username field
              Container(
                decoration: BoxDecoration(
                  color: AppTheme.surfaceVariant,
                  borderRadius: BorderRadius.circular(16),
                  border: Border.all(
                    color: _isAvailable == true
                        ? AppTheme.success
                        : _isAvailable == false
                        ? AppTheme.error
                        : AppTheme.muted.withAlpha(80),
                    width: 1.5,
                  ),
                ),
                child: Row(
                  children: [
                    const SizedBox(width: 16),
                    Text(
                      '@',
                      style: GoogleFonts.manrope(
                        fontSize: 18,
                        fontWeight: FontWeight.w700,
                        color: AppTheme.primary,
                      ),
                    ),
                    const SizedBox(width: 4),
                    Expanded(
                      child: TextField(
                        controller: _usernameController,
                        style: GoogleFonts.manrope(
                          fontSize: 16,
                          color: Colors.white,
                        ),
                        decoration: InputDecoration(
                          hintText: 'username',
                          border: InputBorder.none,
                          enabledBorder: InputBorder.none,
                          focusedBorder: InputBorder.none,
                          contentPadding: const EdgeInsets.symmetric(
                            vertical: 16,
                          ),
                        ),
                        inputFormatters: [
                          FilteringTextInputFormatter.allow(
                            RegExp(r'[a-zA-Z0-9_]'),
                          ),
                          LengthLimitingTextInputFormatter(20),
                        ],
                      ),
                    ),
                    if (_isChecking)
                      const Padding(
                        padding: EdgeInsets.only(right: 16),
                        child: SizedBox(
                          width: 18,
                          height: 18,
                          child: CircularProgressIndicator(
                            strokeWidth: 2,
                            color: AppTheme.primary,
                          ),
                        ),
                      )
                    else if (_isAvailable == true)
                      const Padding(
                        padding: EdgeInsets.only(right: 16),
                        child: Icon(
                          Icons.check_circle_rounded,
                          color: AppTheme.success,
                          size: 20,
                        ),
                      )
                    else if (_isAvailable == false)
                      const Padding(
                        padding: EdgeInsets.only(right: 16),
                        child: Icon(
                          Icons.cancel_rounded,
                          color: AppTheme.error,
                          size: 20,
                        ),
                      ),
                  ],
                ),
              ),
              const SizedBox(height: 12),
              // Availability status
              if (_isAvailable == true)
                Text(
                  '✓ Username is available!',
                  style: GoogleFonts.manrope(
                    fontSize: 13,
                    color: AppTheme.success,
                    fontWeight: FontWeight.w600,
                  ),
                )
              else if (_isAvailable == false &&
                  _usernameController.text.isNotEmpty)
                Text(
                  _isValidFormat(_usernameController.text.trim())
                      ? '✗ Username is already taken'
                      : '✗ 3-20 characters, letters, numbers, underscores only',
                  style: GoogleFonts.manrope(
                    fontSize: 13,
                    color: AppTheme.error,
                  ),
                ),
              const SizedBox(height: 8),
              // Rules
              _RuleRow(
                text: '3-20 characters',
                isValid: _usernameController.text.length >= 3,
              ),
              const SizedBox(height: 4),
              _RuleRow(
                text: 'Letters, numbers, and underscores only',
                isValid:
                    _usernameController.text.isNotEmpty &&
                    RegExp(
                      r'^[a-zA-Z0-9_]+$',
                    ).hasMatch(_usernameController.text),
              ),
              const SizedBox(height: 28),
              // Suggestions
              Text(
                'Suggestions',
                style: GoogleFonts.manrope(
                  fontSize: 14,
                  fontWeight: FontWeight.w700,
                  color: AppTheme.textSecondary,
                ),
              ),
              const SizedBox(height: 12),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: _suggestions
                    .map(
                      (s) => GestureDetector(
                        onTap: () {
                          _usernameController.text = s;
                          _usernameController.selection =
                              TextSelection.fromPosition(
                                TextPosition(offset: s.length),
                              );
                        },
                        child: Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 16,
                            vertical: 8,
                          ),
                          decoration: BoxDecoration(
                            color: AppTheme.surfaceVariant,
                            borderRadius: BorderRadius.circular(20),
                            border: Border.all(
                              color: AppTheme.muted.withAlpha(60),
                            ),
                          ),
                          child: Text(
                            '@$s',
                            style: GoogleFonts.manrope(
                              fontSize: 13,
                              color: AppTheme.textSecondary,
                              fontWeight: FontWeight.w600,
                            ),
                          ),
                        ),
                      ),
                    )
                    .toList(),
              ),
              if (_errorMessage != null) ...[
                const SizedBox(height: 16),
                Container(
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: AppTheme.error.withAlpha(30),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Text(
                    _errorMessage!,
                    style: GoogleFonts.manrope(
                      fontSize: 13,
                      color: AppTheme.error,
                    ),
                  ),
                ),
              ],
              const SizedBox(height: 32),
              GestureDetector(
                onTap: _isLoading ? null : _submit,
                child: Container(
                  height: 54,
                  decoration: BoxDecoration(
                    gradient: _isLoading
                        ? const LinearGradient(
                            colors: [AppTheme.muted, AppTheme.muted],
                          )
                        : AppTheme.primaryGradient,
                    borderRadius: BorderRadius.circular(16),
                    boxShadow: _isLoading
                        ? []
                        : [
                            BoxShadow(
                              color: AppTheme.primary.withAlpha(80),
                              blurRadius: 16,
                              offset: const Offset(0, 4),
                            ),
                          ],
                  ),
                  child: Center(
                    child: _isLoading
                        ? const SizedBox(
                            width: 22,
                            height: 22,
                            child: CircularProgressIndicator(
                              color: Colors.white,
                              strokeWidth: 2,
                            ),
                          )
                        : Text(
                            'Continue',
                            style: GoogleFonts.manrope(
                              fontSize: 16,
                              fontWeight: FontWeight.w700,
                              color: Colors.white,
                            ),
                          ),
                  ),
                ),
              ),
              const SizedBox(height: 32),
            ],
          ),
        ),
      ),
    );
  }
}

class _RuleRow extends StatelessWidget {
  final String text;
  final bool isValid;

  const _RuleRow({required this.text, required this.isValid});

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        Icon(
          isValid
              ? Icons.check_circle_rounded
              : Icons.radio_button_unchecked_rounded,
          size: 14,
          color: isValid ? AppTheme.success : AppTheme.textMuted,
        ),
        const SizedBox(width: 8),
        Text(
          text,
          style: GoogleFonts.manrope(
            fontSize: 12,
            color: isValid ? AppTheme.success : AppTheme.textMuted,
          ),
        ),
      ],
    );
  }
}
