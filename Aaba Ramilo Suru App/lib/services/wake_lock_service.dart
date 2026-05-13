import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';

/// WakeLockService — keeps the screen awake on media-active screens.
///
/// Uses a MethodChannel to call native Android FLAG_KEEP_SCREEN_ON
/// and iOS UIApplication.isIdleTimerDisabled.
/// On web, this is a no-op (browsers handle their own sleep policy).
class WakeLockService {
  WakeLockService._();

  static const MethodChannel _channel = MethodChannel(
    'com.example.arsnepal/wakelock',
  );

  static bool _enabled = false;

  /// Enable screen wake lock — call when entering a media screen.
  static Future<void> enable() async {
    if (kIsWeb || _enabled) return;
    try {
      await _channel.invokeMethod<void>('enable');
      _enabled = true;
    } catch (_) {
      // Silently ignore — non-critical feature
    }
  }

  /// Disable screen wake lock — call when leaving a media screen.
  static Future<void> disable() async {
    if (kIsWeb || !_enabled) return;
    try {
      await _channel.invokeMethod<void>('disable');
      _enabled = false;
    } catch (_) {
      // Silently ignore — non-critical feature
    }
  }

  /// Returns whether the wake lock is currently active.
  static bool get isEnabled => _enabled;
}
