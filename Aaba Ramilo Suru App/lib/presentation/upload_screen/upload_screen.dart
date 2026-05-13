import 'dart:async';
import 'dart:io' if (dart.library.io) 'dart:io';
import 'dart:math' as math;
import 'dart:ui' as ui;

import 'package:camera/camera.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:permission_handler/permission_handler.dart';
import 'package:photo_manager/photo_manager.dart';
import 'package:video_player/video_player.dart';

import '../../theme/app_theme.dart';
import '../../services/wake_lock_service.dart';
import '../../services/draft_service.dart';
import '../../services/api_service.dart';
import '../../services/ars_video_compression_service.dart';
import './widgets/media_picker_screen.dart';

// ─── Enums ────────────────────────────────────────────────────────────────────

enum BottomTab { live, post }

/// Top mode selector: PHOTO, 15s video, 60s video
enum TopMode { photo, s15, s60 }

enum CameraFlashMode { off, on, auto }

// ─── TopMode Extensions ───────────────────────────────────────────────────────

extension TopModeExt on TopMode {
  String get label {
    switch (this) {
      case TopMode.photo:
        return 'PHOTO';
      case TopMode.s15:
        return '15s';
      case TopMode.s60:
        return '60s';
    }
  }

  bool get isVideo => this != TopMode.photo;

  int get maxSeconds {
    switch (this) {
      case TopMode.photo:
        return 0;
      case TopMode.s15:
        return 15;
      case TopMode.s60:
        return 60;
    }
  }
}

// ─── Filter Model ─────────────────────────────────────────────────────────────

class CameraFilter {
  final String name;
  final ColorFilter? colorFilter;
  final Color previewColor;

  const CameraFilter({
    required this.name,
    this.colorFilter,
    required this.previewColor,
  });
}

final List<CameraFilter> kFilters = [
  const CameraFilter(
    name: 'Normal',
    colorFilter: null,
    previewColor: Color(0xFF888888),
  ),
  CameraFilter(
    name: 'Vivid',
    colorFilter: ColorFilter.matrix([
      1.4,
      0,
      0,
      0,
      -20,
      0,
      1.4,
      0,
      0,
      -20,
      0,
      0,
      1.4,
      0,
      -20,
      0,
      0,
      0,
      1,
      0,
    ]),
    previewColor: const Color(0xFFFF6B35),
  ),
  CameraFilter(
    name: 'B&W',
    colorFilter: const ColorFilter.matrix([
      0.2126,
      0.7152,
      0.0722,
      0,
      0,
      0.2126,
      0.7152,
      0.0722,
      0,
      0,
      0,
      0.2126,
      0.7152,
      0.0722,
      0,
      0,
      0,
      0,
      0,
      1,
      0,
    ]),
    previewColor: const Color(0xFF555555),
  ),
  CameraFilter(
    name: 'Sepia',
    colorFilter: const ColorFilter.matrix([
      0.393,
      0.769,
      0.189,
      0,
      0,
      0.349,
      0.686,
      0.168,
      0,
      0,
      0.272,
      0.534,
      0.131,
      0,
      0,
      0,
      0,
      0,
      1,
      0,
    ]),
    previewColor: const Color(0xFFB5651D),
  ),
  CameraFilter(
    name: 'Cool',
    colorFilter: ColorFilter.matrix([
      0.9,
      0,
      0,
      0,
      0,
      0,
      0.9,
      0,
      0,
      0,
      0,
      0,
      1.3,
      0,
      20,
      0,
      0,
      0,
      1,
      0,
    ]),
    previewColor: const Color(0xFF4FC3F7),
  ),
  CameraFilter(
    name: 'Warm',
    colorFilter: ColorFilter.matrix([
      1.3,
      0,
      0,
      0,
      20,
      0,
      1.1,
      0,
      0,
      10,
      0,
      0,
      0.8,
      0,
      -10,
      0,
      0,
      0,
      1,
      0,
    ]),
    previewColor: const Color(0xFFFF8A65),
  ),
  CameraFilter(
    name: 'Vintage',
    colorFilter: ColorFilter.matrix([
      0.9,
      0.1,
      0.1,
      0,
      10,
      0.05,
      0.85,
      0.05,
      0,
      5,
      0.1,
      0.1,
      0.7,
      0,
      -5,
      0,
      0,
      0,
      1,
      0,
    ]),
    previewColor: const Color(0xFFD4A574),
  ),
  CameraFilter(
    name: 'Fade',
    colorFilter: ColorFilter.matrix([
      0.8,
      0,
      0,
      0,
      40,
      0,
      0.8,
      0,
      0,
      40,
      0,
      0,
      0.8,
      0,
      40,
      0,
      0,
      0,
      1,
      0,
    ]),
    previewColor: const Color(0xFFCCCCCC),
  ),
  CameraFilter(
    name: 'Drama',
    colorFilter: ColorFilter.matrix([
      1.5,
      -0.2,
      -0.2,
      0,
      -20,
      -0.2,
      1.5,
      -0.2,
      0,
      -20,
      -0.2,
      -0.2,
      1.5,
      0,
      -20,
      0,
      0,
      0,
      1,
      0,
    ]),
    previewColor: const Color(0xFF7B1FA2),
  ),
  CameraFilter(
    name: 'Neon',
    colorFilter: ColorFilter.matrix([
      0.5,
      0,
      0.5,
      0,
      50,
      0,
      1.2,
      0,
      0,
      0,
      0.5,
      0,
      0.5,
      0,
      50,
      0,
      0,
      0,
      1,
      0,
    ]),
    previewColor: const Color(0xFF00E5FF),
  ),
  CameraFilter(
    name: 'Golden',
    colorFilter: ColorFilter.matrix([
      1.3,
      0.1,
      0,
      0,
      20,
      0.1,
      1.1,
      0,
      0,
      10,
      0,
      0,
      0.6,
      0,
      -10,
      0,
      0,
      0,
      1,
      0,
    ]),
    previewColor: const Color(0xFFFFD700),
  ),
  CameraFilter(
    name: 'Matte',
    colorFilter: ColorFilter.matrix([
      0.85,
      0.05,
      0.05,
      0,
      15,
      0.05,
      0.85,
      0.05,
      0,
      15,
      0.05,
      0.05,
      0.85,
      0,
      15,
      0,
      0,
      0,
      1,
      0,
    ]),
    previewColor: const Color(0xFF9E9E9E),
  ),
  CameraFilter(
    name: 'Lomo',
    colorFilter: ColorFilter.matrix([
      1.2,
      0,
      0,
      0,
      -10,
      0,
      1.0,
      0,
      0,
      0,
      0,
      0,
      1.4,
      0,
      -10,
      0,
      0,
      0,
      1,
      0,
    ]),
    previewColor: const Color(0xFF5C6BC0),
  ),
  CameraFilter(
    name: 'Sunset',
    colorFilter: ColorFilter.matrix([
      1.4,
      0,
      0,
      0,
      30,
      0,
      0.9,
      0,
      0,
      10,
      0,
      0,
      0.6,
      0,
      -20,
      0,
      0,
      0,
      1,
      0,
    ]),
    previewColor: const Color(0xFFFF5722),
  ),
  CameraFilter(
    name: 'Forest',
    colorFilter: ColorFilter.matrix([
      0.7,
      0.1,
      0,
      0,
      0,
      0.1,
      1.3,
      0.1,
      0,
      10,
      0,
      0.1,
      0.7,
      0,
      0,
      0,
      0,
      0,
      0,
      1,
      0,
    ]),
    previewColor: const Color(0xFF388E3C),
  ),
  CameraFilter(
    name: 'Ocean',
    colorFilter: ColorFilter.matrix([
      0.6,
      0,
      0.1,
      0,
      0,
      0,
      1.0,
      0.1,
      0,
      10,
      0.1,
      0.1,
      1.4,
      0,
      20,
      0,
      0,
      0,
      1,
      0,
    ]),
    previewColor: const Color(0xFF0288D1),
  ),
];

// ─── Effects Model ────────────────────────────────────────────────────────────

class CameraEffect {
  final String name;
  final IconData icon;
  final Color color;
  final ColorFilter? colorFilter;

  const CameraEffect({
    required this.name,
    required this.icon,
    required this.color,
    this.colorFilter,
  });
}

final List<CameraEffect> kEffects = [
  const CameraEffect(
    name: 'None',
    icon: Icons.block_rounded,
    color: Color(0xFF555555),
  ),
  const CameraEffect(
    name: 'Dog Face',
    icon: Icons.pets_rounded,
    color: Color(0xFFFF9800),
  ),
  const CameraEffect(
    name: 'Cat Face',
    icon: Icons.catching_pokemon_rounded,
    color: Color(0xFFE91E63),
  ),
  const CameraEffect(
    name: 'Anime',
    icon: Icons.face_retouching_natural_rounded,
    color: Color(0xFF9C27B0),
  ),
  CameraEffect(
    name: 'Beauty',
    icon: Icons.auto_awesome_rounded,
    color: const Color(0xFFFF4081),
    colorFilter: ColorFilter.matrix([
      1.1,
      0,
      0,
      0,
      10,
      0,
      1.1,
      0,
      0,
      10,
      0,
      0,
      1.1,
      0,
      10,
      0,
      0,
      0,
      1,
      0,
    ]),
  ),
  CameraEffect(
    name: 'Smooth',
    icon: Icons.blur_on_rounded,
    color: const Color(0xFF00BCD4),
    colorFilter: ColorFilter.matrix([
      1.05,
      0,
      0,
      0,
      5,
      0,
      1.05,
      0,
      0,
      5,
      0,
      0,
      1.05,
      0,
      5,
      0,
      0,
      0,
      1,
      0,
    ]),
  ),
  CameraEffect(
    name: 'Distort',
    icon: Icons.waves_rounded,
    color: const Color(0xFF4CAF50),
    colorFilter: ColorFilter.matrix([
      1.3,
      0.3,
      -0.3,
      0,
      0,
      -0.3,
      1.3,
      0.3,
      0,
      0,
      0.3,
      -0.3,
      1.3,
      0,
      0,
      0,
      0,
      0,
      1,
      0,
    ]),
  ),
  CameraEffect(
    name: 'Big Eyes',
    icon: Icons.remove_red_eye_rounded,
    color: const Color(0xFF3F51B5),
    colorFilter: ColorFilter.matrix([
      1.2,
      0,
      0,
      0,
      0,
      0,
      1.2,
      0,
      0,
      0,
      0,
      0,
      0.9,
      0,
      0,
      0,
      0,
      0,
      1,
      0,
    ]),
  ),
  const CameraEffect(
    name: 'AR Mask',
    icon: Icons.masks_rounded,
    color: Color(0xFF607D8B),
  ),
  CameraEffect(
    name: 'Vintage',
    icon: Icons.camera_rounded,
    color: const Color(0xFFD4A574),
    colorFilter: ColorFilter.matrix([
      0.9,
      0.1,
      0.1,
      0,
      10,
      0.05,
      0.85,
      0.05,
      0,
      5,
      0.1,
      0.1,
      0.7,
      0,
      -5,
      0,
      0,
      0,
      1,
      0,
    ]),
  ),
  CameraEffect(
    name: 'B&W',
    icon: Icons.contrast_rounded,
    color: const Color(0xFF333333),
    colorFilter: const ColorFilter.matrix([
      0.2126,
      0.7152,
      0.0722,
      0,
      0,
      0.2126,
      0.7152,
      0.0722,
      0,
      0,
      0.2126,
      0.7152,
      0.0722,
      0,
      0,
      0,
      0,
      0,
      1,
      0,
    ]),
  ),
  CameraEffect(
    name: 'Cinematic',
    icon: Icons.movie_filter_rounded,
    color: const Color(0xFF795548),
    colorFilter: ColorFilter.matrix([
      1.1,
      0.05,
      0,
      0,
      -10,
      0,
      0.95,
      0.05,
      0,
      -5,
      0,
      0.05,
      0.85,
      0,
      -10,
      0,
      0,
      0,
      1,
      0,
    ]),
  ),
  CameraEffect(
    name: 'Neon Glow',
    icon: Icons.flare_rounded,
    color: const Color(0xFF00E5FF),
    colorFilter: ColorFilter.matrix([
      0.5,
      0,
      0.5,
      0,
      50,
      0,
      1.2,
      0,
      0,
      0,
      0.5,
      0,
      0.5,
      0,
      50,
      0,
      0,
      0,
      1,
      0,
    ]),
  ),
  CameraEffect(
    name: 'Blur BG',
    icon: Icons.blur_circular_rounded,
    color: const Color(0xFF9E9E9E),
    colorFilter: ColorFilter.matrix([
      0.8,
      0.05,
      0.05,
      0,
      15,
      0.05,
      0.8,
      0.05,
      0,
      15,
      0.05,
      0.05,
      0.8,
      0,
      15,
      0,
      0,
      0,
      1,
      0,
    ]),
  ),
  CameraEffect(
    name: 'Sparkles',
    icon: Icons.star_rounded,
    color: const Color(0xFFFFD700),
    colorFilter: ColorFilter.matrix([
      1.3,
      0.1,
      0,
      0,
      20,
      0.1,
      1.2,
      0,
      0,
      15,
      0,
      0,
      0.8,
      0,
      5,
      0,
      0,
      0,
      1,
      0,
    ]),
  ),
];

// ─── ARS Recording Progress Painter ─────────────────────────────────────────

class _ARSProgressPainter extends CustomPainter {
  final double progress;
  final double strokeWidth;

  const _ARSProgressPainter({required this.progress, this.strokeWidth = 4.5});

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final radius = (size.width - strokeWidth) / 2;

    // Track
    final trackPaint = Paint()
      ..color = Colors.white.withAlpha(50)
      ..style = PaintingStyle.stroke
      ..strokeWidth = strokeWidth
      ..strokeCap = StrokeCap.round;
    canvas.drawCircle(center, radius, trackPaint);

    // Progress arc
    final progressPaint = Paint()
      ..color = const Color(0xFFFF2D55)
      ..style = PaintingStyle.stroke
      ..strokeWidth = strokeWidth
      ..strokeCap = StrokeCap.round;

    canvas.drawArc(
      Rect.fromCircle(center: center, radius: radius),
      -math.pi / 2,
      2 * math.pi * progress,
      false,
      progressPaint,
    );
  }

  @override
  bool shouldRepaint(_ARSProgressPainter oldDelegate) =>
      oldDelegate.progress != progress;
}

// ─── Main Upload Screen ───────────────────────────────────────────────────────

class UploadScreen extends StatefulWidget {
  const UploadScreen({super.key});

  @override
  State<UploadScreen> createState() => _UploadScreenState();
}

class _UploadScreenState extends State<UploadScreen>
    with TickerProviderStateMixin {
  // ── Camera state ──────────────────────────────────────────────────────────
  CameraController? _cameraController;
  List<CameraDescription> _cameras = [];
  bool _cameraInitialized = false;
  bool _isSwitchingCamera = false;
  int _currentCameraIndex = 0;
  bool _isLoadingCamera = true;
  bool _permissionDenied = false;

  // ── Flash state ───────────────────────────────────────────────────────────
  CameraFlashMode _flashMode = CameraFlashMode.off;

  // ── Timer state ───────────────────────────────────────────────────────────
  int _timerSeconds = 0;
  bool _isCountingDown = false;
  int _countdownValue = 0;
  Timer? _countdownTimer;

  // ── Recording state ───────────────────────────────────────────────────────
  bool _isRecording = false;
  Timer? _recordingTimer;
  int _recordingElapsedMs = 0;
  static const int _recordingTickMs = 50;

  // ── Bottom tab (LIVE / POST) ──────────────────────────────────────────────
  BottomTab _activeTab = BottomTab.post;

  // ── Top mode selector (60s / 15s / PHOTO) ────────────────────────────────
  TopMode _topMode = TopMode.photo;

  // ── Filter state ──────────────────────────────────────────────────────────
  final int _selectedFilterIndex = 0;

  // ── Effects state ─────────────────────────────────────────────────────────
  int _selectedEffectIndex = 0;
  bool _showEffectsPanel = false;

  // ── Timer picker overlay ──────────────────────────────────────────────────
  bool _showTimerPicker = false;

  // ── Animation controllers ─────────────────────────────────────────────────
  late AnimationController _countdownAnim;
  late AnimationController _captureButtonAnim;
  late AnimationController _effectsPanelAnim;
  late AnimationController _modeTransitionAnim;

  @override
  void initState() {
    super.initState();
    _countdownAnim = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 900),
    );
    _captureButtonAnim = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 300),
    );
    _effectsPanelAnim = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 320),
    );
    _modeTransitionAnim = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 200),
    );
    _requestPermissionAndInit();
  }

  // ── Permission & Camera Init ──────────────────────────────────────────────

  Future<void> _requestPermissionAndInit() async {
    if (kIsWeb) {
      await _initCamera();
      return;
    }
    final status = await Permission.camera.request();
    if (status.isGranted) {
      await _initCamera();
    } else {
      if (mounted) {
        setState(() {
          _permissionDenied = true;
          _isLoadingCamera = false;
        });
      }
    }
  }

  Future<void> _initCamera() async {
    if (kIsWeb) {
      if (mounted) setState(() => _isLoadingCamera = false);
      return;
    }
    try {
      _cameras = await availableCameras();
      if (_cameras.isEmpty) {
        if (mounted) setState(() => _isLoadingCamera = false);
        return;
      }
      final backIdx = _cameras.indexWhere(
        (c) => c.lensDirection == CameraLensDirection.back,
      );
      _currentCameraIndex = backIdx >= 0 ? backIdx : 0;
      await _startCameraController(_cameras[_currentCameraIndex]);
      WakeLockService.enable();
    } catch (e) {
      if (mounted) setState(() => _isLoadingCamera = false);
    }
  }

  Future<void> _startCameraController(CameraDescription camera) async {
    final controller = CameraController(
      camera,
      ResolutionPreset.high,
      enableAudio: true,
      imageFormatGroup: ImageFormatGroup.jpeg,
    );
    try {
      await controller.initialize();
      try {
        await controller.setFocusMode(FocusMode.auto);
      } catch (_) {}
      await _applyFlashToController(controller);
      if (mounted) {
        setState(() {
          _cameraController = controller;
          _cameraInitialized = true;
          _isLoadingCamera = false;
          _isSwitchingCamera = false;
        });
      } else {
        await controller.dispose();
      }
    } catch (e) {
      await controller.dispose();
      if (mounted) {
        setState(() {
          _isLoadingCamera = false;
          _isSwitchingCamera = false;
        });
      }
    }
  }

  Future<void> _applyFlashToController(CameraController controller) async {
    if (kIsWeb) return;
    try {
      switch (_flashMode) {
        case CameraFlashMode.off:
          await controller.setFlashMode(FlashMode.off);
          break;
        case CameraFlashMode.on:
          await controller.setFlashMode(FlashMode.always);
          break;
        case CameraFlashMode.auto:
          await controller.setFlashMode(FlashMode.auto);
          break;
      }
    } catch (_) {}
  }

  // ── Camera flip ───────────────────────────────────────────────────────────

  Future<void> _flipCamera() async {
    if (_cameras.length < 2 || _isSwitchingCamera || _isRecording) return;
    setState(() => _isSwitchingCamera = true);
    final oldController = _cameraController;
    _cameraController = null;
    _currentCameraIndex = (_currentCameraIndex + 1) % _cameras.length;
    try {
      await oldController?.dispose();
    } catch (_) {}
    await _startCameraController(_cameras[_currentCameraIndex]);
    HapticFeedback.lightImpact();
  }

  // ── Flash ─────────────────────────────────────────────────────────────────

  void _cycleFlash() {
    if (_isRecording) return;
    setState(() {
      switch (_flashMode) {
        case CameraFlashMode.off:
          _flashMode = CameraFlashMode.on;
          break;
        case CameraFlashMode.on:
          _flashMode = CameraFlashMode.auto;
          break;
        case CameraFlashMode.auto:
          _flashMode = CameraFlashMode.off;
          break;
      }
    });
    if (_cameraController != null && _cameraInitialized) {
      _applyFlashToController(_cameraController!);
    }
  }

  IconData get _flashIcon {
    switch (_flashMode) {
      case CameraFlashMode.off:
        return Icons.flash_off_rounded;
      case CameraFlashMode.on:
        return Icons.flash_on_rounded;
      case CameraFlashMode.auto:
        return Icons.flash_auto_rounded;
    }
  }

  Color get _flashColor {
    switch (_flashMode) {
      case CameraFlashMode.off:
        return Colors.white;
      case CameraFlashMode.on:
        return Colors.yellowAccent;
      case CameraFlashMode.auto:
        return Colors.orangeAccent;
    }
  }

  // ── Timer ─────────────────────────────────────────────────────────────────

  void _toggleTimerPicker() {
    if (_isRecording) return;
    setState(() => _showTimerPicker = !_showTimerPicker);
  }

  void _selectTimer(int seconds) {
    setState(() {
      _timerSeconds = seconds;
      _showTimerPicker = false;
    });
  }

  Future<void> _startCountdownThenCapture(VoidCallback captureAction) async {
    if (_isCountingDown) return;
    if (_timerSeconds == 0) {
      captureAction();
      return;
    }
    setState(() {
      _isCountingDown = true;
      _countdownValue = _timerSeconds;
    });
    for (int i = _timerSeconds; i > 0; i--) {
      if (!mounted || !_isCountingDown) break;
      setState(() => _countdownValue = i);
      _countdownAnim.forward(from: 0);
      await Future.delayed(const Duration(seconds: 1));
    }
    if (mounted && _isCountingDown) {
      setState(() => _isCountingDown = false);
      captureAction();
    }
  }

  void _cancelCountdown() {
    _countdownTimer?.cancel();
    setState(() {
      _isCountingDown = false;
      _countdownValue = 0;
    });
  }

  // ── Recording ─────────────────────────────────────────────────────────────

  Future<void> _startRecording() async {
    if (_cameraController == null || !_cameraInitialized) return;
    try {
      await _cameraController!.startVideoRecording();
      setState(() {
        _isRecording = true;
        _recordingElapsedMs = 0;
      });
      _captureButtonAnim.forward();
      HapticFeedback.mediumImpact();

      _recordingTimer = Timer.periodic(
        Duration(milliseconds: _recordingTickMs),
        (timer) {
          if (!mounted) {
            timer.cancel();
            return;
          }
          setState(() => _recordingElapsedMs += _recordingTickMs);
          final maxMs = _topMode.maxSeconds * 1000;
          if (_recordingElapsedMs >= maxMs) {
            timer.cancel();
            _stopRecording();
          }
        },
      );
    } catch (e) {
      // ignore
    }
  }

  Future<void> _stopRecording() async {
    if (_cameraController == null || !_isRecording) return;
    _recordingTimer?.cancel();
    _recordingTimer = null;
    try {
      final file = await _cameraController!.stopVideoRecording();
      _captureButtonAnim.reverse();
      setState(() {
        _isRecording = false;
        _recordingElapsedMs = 0;
      });
      HapticFeedback.mediumImpact();
      if (mounted) {
        Navigator.of(context).push(
          MaterialPageRoute(
            builder: (_) => PreviewVideoScreen(
              videoFile: XFile(file.path),
              forceIsVideo: true,
            ),
          ),
        );
      }
    } catch (e) {
      _captureButtonAnim.reverse();
      setState(() {
        _isRecording = false;
        _recordingElapsedMs = 0;
      });
    }
  }

  // ── Photo capture ─────────────────────────────────────────────────────────

  Future<void> _capturePhoto() async {
    if (_cameraController == null || !_cameraInitialized) return;
    try {
      if (_flashMode == CameraFlashMode.on) {
        try {
          await _cameraController!.setFlashMode(FlashMode.torch);
          await Future.delayed(const Duration(milliseconds: 100));
        } catch (_) {}
      }
      HapticFeedback.mediumImpact();
      final XFile photo = await _cameraController!.takePicture();
      await _applyFlashToController(_cameraController!);
      if (mounted) {
        Navigator.of(context).push(
          MaterialPageRoute(
            builder: (_) =>
                PreviewVideoScreen(videoFile: photo, forceIsVideo: false),
          ),
        );
      }
    } catch (e) {
      // ignore
    }
  }

  // ── Gallery picker ────────────────────────────────────────────────────────

  Future<void> _pickFromGallery() async {
    if (_isRecording) return;
    try {
      final MediaPickerResult? result = await MediaPickerScreen.show(context);
      if (result != null && mounted) {
        Navigator.of(context).push(
          MaterialPageRoute(
            builder: (_) => PreviewVideoScreen(
              videoFile: result.file,
              forceIsVideo: result.isVideo,
              mediaAspectRatio: result.aspectRatio,
              mediaWidth: result.width,
              mediaHeight: result.height,
            ),
          ),
        );
      }
    } catch (e) {
      // ignore
    }
  }

  // ── Effects panel ─────────────────────────────────────────────────────────

  void _toggleEffectsPanel() {
    if (_isRecording) return;
    setState(() => _showEffectsPanel = !_showEffectsPanel);
    if (_showEffectsPanel) {
      _effectsPanelAnim.forward();
    } else {
      _effectsPanelAnim.reverse();
    }
  }

  void _selectEffect(int index) {
    setState(() => _selectedEffectIndex = index);
    HapticFeedback.selectionClick();
  }

  // ── Active color filter (effect overrides filter) ─────────────────────────

  ColorFilter? get _activeColorFilter {
    final effect = kEffects[_selectedEffectIndex];
    if (effect.colorFilter != null) return effect.colorFilter;
    final filter = kFilters[_selectedFilterIndex];
    return filter.colorFilter;
  }

  // ── Recording progress ────────────────────────────────────────────────────

  double get _recordingProgress {
    if (!_isRecording || _topMode.maxSeconds == 0) return 0.0;
    return (_recordingElapsedMs / (_topMode.maxSeconds * 1000)).clamp(0.0, 1.0);
  }

  String get _recordingTimeDisplay {
    final elapsed = _recordingElapsedMs ~/ 1000;
    final max = _topMode.maxSeconds;
    final remaining = max - elapsed;
    if (remaining <= 0) return '0s';
    if (remaining >= 60) {
      final m = remaining ~/ 60;
      final s = remaining % 60;
      return s > 0 ? '${m}m${s}s' : '${m}m';
    }
    return '${remaining}s';
  }

  // ── Dispose ───────────────────────────────────────────────────────────────

  @override
  void dispose() {
    _countdownAnim.dispose();
    _captureButtonAnim.dispose();
    _effectsPanelAnim.dispose();
    _modeTransitionAnim.dispose();
    _countdownTimer?.cancel();
    _recordingTimer?.cancel();
    _cameraController?.dispose();
    WakeLockService.disable();
    super.dispose();
  }

  // ── Build ─────────────────────────────────────────────────────────────────

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.black,
      body: Stack(
        fit: StackFit.expand,
        children: [
          // ── Camera background ──────────────────────────────────────────
          _buildCameraBackground(),

          // ── Top bar ────────────────────────────────────────────────────
          _buildTopBar(),

          // ── Right side tools ───────────────────────────────────────────
          _buildRightSideTools(),

          // ── Bottom area ────────────────────────────────────────────────
          _buildBottomArea(),

          // ── Effects panel (slide-up modal) ─────────────────────────────
          if (_showEffectsPanel) _buildEffectsPanel(),

          // ── Timer picker overlay ───────────────────────────────────────
          if (_showTimerPicker) _buildTimerPickerOverlay(),

          // ── Countdown overlay ──────────────────────────────────────────
          if (_isCountingDown) _buildCountdownOverlay(),

          // ── Recording indicator ────────────────────────────────────────
          if (_isRecording) _buildRecordingIndicator(),
        ],
      ),
    );
  }

  // ── Camera background ─────────────────────────────────────────────────────

  Widget _buildCameraBackground() {
    if (_isLoadingCamera) {
      return const Center(
        child: CircularProgressIndicator(color: AppTheme.primary),
      );
    }
    if (_permissionDenied) {
      return _buildPermissionDenied();
    }

    Widget cameraWidget;
    if (_cameraInitialized && _cameraController != null) {
      cameraWidget = _buildAspectCorrectCameraPreview();
    } else {
      cameraWidget = Container(
        color: Colors.black87,
        child: Center(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Container(
                width: 80,
                height: 80,
                decoration: BoxDecoration(
                  color: AppTheme.primary.withAlpha(40),
                  shape: BoxShape.circle,
                ),
                child: const Icon(
                  Icons.videocam_rounded,
                  color: AppTheme.primary,
                  size: 40,
                ),
              ),
              const SizedBox(height: 16),
              Text(
                'Tap the button to record',
                style: GoogleFonts.manrope(fontSize: 14, color: Colors.white70),
              ),
            ],
          ),
        ),
      );
    }

    final colorFilter = _activeColorFilter;
    Widget filtered = colorFilter != null
        ? ColorFiltered(colorFilter: colorFilter, child: cameraWidget)
        : cameraWidget;

    return Stack(
      fit: StackFit.expand,
      children: [
        filtered,
        if (_isSwitchingCamera)
          Container(
            color: Colors.black.withAlpha(180),
            child: const Center(
              child: CircularProgressIndicator(
                color: Colors.white,
                strokeWidth: 2,
              ),
            ),
          ),
      ],
    );
  }

  Widget _buildPermissionDenied() {
    return Container(
      color: Colors.black,
      child: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              width: 80,
              height: 80,
              decoration: BoxDecoration(
                color: AppTheme.primary.withAlpha(40),
                shape: BoxShape.circle,
              ),
              child: const Icon(
                Icons.camera_alt_rounded,
                color: AppTheme.primary,
                size: 40,
              ),
            ),
            const SizedBox(height: 16),
            Text(
              'Camera permission required',
              style: GoogleFonts.manrope(
                fontSize: 16,
                fontWeight: FontWeight.w700,
                color: Colors.white,
              ),
            ),
            const SizedBox(height: 8),
            Text(
              'Please allow camera access to continue',
              style: GoogleFonts.manrope(fontSize: 13, color: Colors.white60),
            ),
            const SizedBox(height: 24),
            GestureDetector(
              onTap: () async => await openAppSettings(),
              child: Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 28,
                  vertical: 12,
                ),
                decoration: BoxDecoration(
                  gradient: AppTheme.primaryGradient,
                  borderRadius: BorderRadius.circular(24),
                ),
                child: Text(
                  'Open Settings',
                  style: GoogleFonts.manrope(
                    fontSize: 14,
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
  }

  Widget _buildAspectCorrectCameraPreview() {
    final controller = _cameraController!;
    final previewSize = controller.value.previewSize;
    if (previewSize == null) return CameraPreview(controller);
    final screenSize = MediaQuery.of(context).size;
    final isPortrait = screenSize.height > screenSize.width;
    final previewAspect = isPortrait
        ? previewSize.height / previewSize.width
        : previewSize.width / previewSize.height;
    return ClipRect(
      child: OverflowBox(
        alignment: Alignment.center,
        child: FittedBox(
          fit: BoxFit.cover,
          child: SizedBox(
            width: screenSize.width,
            height: screenSize.width / previewAspect,
            child: CameraPreview(controller),
          ),
        ),
      ),
    );
  }

  // ── Top bar ───────────────────────────────────────────────────────────────

  Widget _buildTopBar() {
    return Positioned(
      top: 0,
      left: 0,
      right: 0,
      child: SafeArea(
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
          child: Row(
            children: [
              GestureDetector(
                onTap: _isRecording ? null : () => Navigator.of(context).pop(),
                child: AnimatedOpacity(
                  opacity: _isRecording ? 0.3 : 1.0,
                  duration: const Duration(milliseconds: 200),
                  child: const Icon(Icons.close, color: Colors.white, size: 28),
                ),
              ),
              const Spacer(),
              GestureDetector(
                onTap: _isRecording ? null : () {},
                child: Container(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 18,
                    vertical: 8,
                  ),
                  decoration: BoxDecoration(
                    color: Colors.black.withAlpha(160),
                    borderRadius: BorderRadius.circular(24),
                  ),
                  child: Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      const Icon(
                        Icons.music_note_rounded,
                        color: Colors.white,
                        size: 16,
                      ),
                      const SizedBox(width: 6),
                      Text(
                        'Add sound',
                        style: GoogleFonts.manrope(
                          fontSize: 14,
                          fontWeight: FontWeight.w600,
                          color: Colors.white,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              const Spacer(),
              const SizedBox(width: 28),
            ],
          ),
        ),
      ),
    );
  }

  // ── Right side tools ──────────────────────────────────────────────────────

  Widget _buildRightSideTools() {
    return Positioned(
      right: 10,
      top: 0,
      bottom: 0,
      child: SafeArea(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            GestureDetector(
              onTap: _isRecording ? null : _cycleFlash,
              child: AnimatedOpacity(
                opacity: _isRecording ? 0.3 : 1.0,
                duration: const Duration(milliseconds: 200),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    AnimatedSwitcher(
                      duration: const Duration(milliseconds: 200),
                      child: Icon(
                        _flashIcon,
                        key: ValueKey(_flashMode),
                        color: _flashColor,
                        size: 28,
                      ),
                    ),
                    if (_flashMode != CameraFlashMode.off)
                      Padding(
                        padding: const EdgeInsets.only(top: 2),
                        child: Text(
                          _flashMode == CameraFlashMode.on ? 'ON' : 'AUTO',
                          style: GoogleFonts.manrope(
                            fontSize: 9,
                            fontWeight: FontWeight.w700,
                            color: _flashColor,
                          ),
                        ),
                      ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 22),
            GestureDetector(
              onTap: _isRecording ? null : _toggleTimerPicker,
              child: AnimatedOpacity(
                opacity: _isRecording ? 0.3 : 1.0,
                duration: const Duration(milliseconds: 200),
                child: Stack(
                  clipBehavior: Clip.none,
                  children: [
                    Icon(
                      Icons.timer_outlined,
                      color: _timerSeconds > 0
                          ? AppTheme.primary
                          : Colors.white,
                      size: 28,
                    ),
                    if (_timerSeconds > 0)
                      Positioned(
                        right: -6,
                        top: -6,
                        child: Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 4,
                            vertical: 1,
                          ),
                          decoration: BoxDecoration(
                            color: AppTheme.primary,
                            borderRadius: BorderRadius.circular(8),
                          ),
                          child: Text(
                            '${_timerSeconds}s',
                            style: GoogleFonts.manrope(
                              fontSize: 9,
                              fontWeight: FontWeight.w700,
                              color: Colors.white,
                            ),
                          ),
                        ),
                      ),
                  ],
                ),
              ),
            ),
            const SizedBox(height: 22),
            GestureDetector(
              onTap: (_isSwitchingCamera || _isRecording) ? null : _flipCamera,
              child: AnimatedOpacity(
                opacity: (_isSwitchingCamera || _isRecording) ? 0.3 : 1.0,
                duration: const Duration(milliseconds: 200),
                child: const Icon(
                  Icons.flip_camera_ios_rounded,
                  color: Colors.white,
                  size: 28,
                ),
              ),
            ),
            const SizedBox(height: 22),
            _SideToolButton(icon: Icons.grid_view_rounded, onTap: () {}),
            const SizedBox(height: 22),
            _SideToolButton(
              icon: Icons.auto_awesome_rounded,
              onTap: () {},
              badge: true,
            ),
          ],
        ),
      ),
    );
  }

  // ── Bottom area ───────────────────────────────────────────────────────────

  Widget _buildBottomArea() {
    return Positioned(
      bottom: 0,
      left: 0,
      right: 0,
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          if (_activeTab == BottomTab.live)
            _buildLivePlaceholder()
          else
            _buildPostControls(),
          const SizedBox(height: 16),
          // Bottom tab bar: LIVE | POST
          _buildBottomTabs(),
          const SizedBox(height: 28),
        ],
      ),
    );
  }

  Widget _buildLivePlaceholder() {
    return Padding(
      padding: const EdgeInsets.only(bottom: 16),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Container(
            width: 80,
            height: 80,
            decoration: BoxDecoration(
              color: AppTheme.gold.withAlpha(30),
              shape: BoxShape.circle,
              border: Border.all(color: AppTheme.gold.withAlpha(80), width: 2),
            ),
            child: const Icon(
              Icons.live_tv_rounded,
              color: AppTheme.gold,
              size: 40,
            ),
          ),
          const SizedBox(height: 12),
          ShaderMask(
            shaderCallback: (b) => AppTheme.primaryGradient.createShader(b),
            child: Text(
              'LIVE Coming Soon',
              style: GoogleFonts.manrope(
                fontSize: 20,
                fontWeight: FontWeight.w800,
                color: Colors.white,
              ),
            ),
          ),
          const SizedBox(height: 6),
          Text(
            'Live streaming will be available soon!',
            style: GoogleFonts.manrope(fontSize: 13, color: Colors.white60),
          ),
        ],
      ),
    );
  }

  /// POST mode controls:
  /// [ Top mode selector: 60s | 15s | PHOTO ]
  /// [ Effects ] [ Capture Button ] [ Gallery ]
  Widget _buildPostControls() {
    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        // ── Top mode selector row ──────────────────────────────────────
        _buildTopModeSelector(),
        const SizedBox(height: 20),
        // ── Capture row: Effects | Capture Button | Gallery ────────────
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 32),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            crossAxisAlignment: CrossAxisAlignment.center,
            children: [
              // Left: Effects button
              _buildEffectsButton(),

              // Center: ARS capture button
              _buildARSCaptureButton(),

              // Right: Gallery button
              _buildGalleryButton(),
            ],
          ),
        ),
      ],
    );
  }

  // ── Effects button ────────────────────────────────────────────────────────

  Widget _buildEffectsButton() {
    final isActive = _showEffectsPanel || _selectedEffectIndex > 0;
    return GestureDetector(
      onTap: _isRecording ? null : _toggleEffectsPanel,
      child: AnimatedOpacity(
        opacity: _isRecording ? 0.3 : 1.0,
        duration: const Duration(milliseconds: 200),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            AnimatedContainer(
              duration: const Duration(milliseconds: 200),
              width: 54,
              height: 54,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                color: isActive
                    ? const Color(0xFFFF2D55).withAlpha(50)
                    : Colors.black.withAlpha(120),
                border: Border.all(
                  color: isActive
                      ? const Color(0xFFFF2D55)
                      : Colors.white.withAlpha(80),
                  width: isActive ? 2 : 1,
                ),
              ),
              child: Icon(
                Icons.auto_fix_high_rounded,
                color: isActive ? const Color(0xFFFF2D55) : Colors.white,
                size: 24,
              ),
            ),
            const SizedBox(height: 5),
            Text(
              'Effects',
              style: GoogleFonts.manrope(
                fontSize: 11,
                fontWeight: FontWeight.w600,
                color: isActive ? const Color(0xFFFF2D55) : Colors.white70,
              ),
            ),
          ],
        ),
      ),
    );
  }

  // ── Gallery button ────────────────────────────────────────────────────────

  Widget _buildGalleryButton() {
    return GestureDetector(
      onTap: (_isCountingDown || _isRecording) ? null : _pickFromGallery,
      child: AnimatedOpacity(
        opacity: (_isCountingDown || _isRecording) ? 0.3 : 1.0,
        duration: const Duration(milliseconds: 200),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            _LatestGalleryThumbnail(),
            const SizedBox(height: 5),
            Text(
              'Gallery',
              style: GoogleFonts.manrope(
                fontSize: 11,
                fontWeight: FontWeight.w600,
                color: Colors.white70,
              ),
            ),
          ],
        ),
      ),
    );
  }

  // ── Top mode selector: [ 60s ] [ 15s ] [ PHOTO ] ─────────────────────────

  Widget _buildTopModeSelector() {
    // Display order: 60s | 15s | PHOTO (left to right)
    final modes = [TopMode.s60, TopMode.s15, TopMode.photo];
    return Row(
      mainAxisAlignment: MainAxisAlignment.center,
      children: modes.map((mode) {
        final isActive = _topMode == mode;
        return GestureDetector(
          onTap: _isRecording
              ? null
              : () {
                  if (_topMode != mode) {
                    setState(() => _topMode = mode);
                    _modeTransitionAnim.forward(from: 0);
                    HapticFeedback.selectionClick();
                  }
                },
          child: AnimatedOpacity(
            opacity: _isRecording ? 0.4 : 1.0,
            duration: const Duration(milliseconds: 200),
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 14),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  AnimatedDefaultTextStyle(
                    duration: const Duration(milliseconds: 200),
                    style: GoogleFonts.manrope(
                      fontSize: isActive ? 15 : 13,
                      fontWeight: isActive ? FontWeight.w800 : FontWeight.w500,
                      color: isActive ? Colors.white : Colors.white54,
                      letterSpacing: mode == TopMode.photo ? 1.2 : 0.5,
                    ),
                    child: Text(mode.label),
                  ),
                  const SizedBox(height: 4),
                  AnimatedContainer(
                    duration: const Duration(milliseconds: 200),
                    curve: Curves.easeOut,
                    width: isActive ? (mode == TopMode.photo ? 28 : 18) : 0,
                    height: isActive ? 3 : 0,
                    decoration: BoxDecoration(
                      color: Colors.white,
                      borderRadius: BorderRadius.circular(2),
                    ),
                  ),
                ],
              ),
            ),
          ),
        );
      }).toList(),
    );
  }

  // ── ARS-style capture button ──────────────────────────────────────────────

  Widget _buildARSCaptureButton() {
    final isPhoto = _topMode == TopMode.photo;
    const outerSize = 92.0;
    const innerSize = 72.0;

    return GestureDetector(
      onTap: _isCountingDown
          ? _cancelCountdown
          : (isPhoto
                ? () => _startCountdownThenCapture(_capturePhoto)
                : (_isRecording
                      ? _stopRecording
                      : () => _startCountdownThenCapture(_startRecording))),
      child: SizedBox(
        width: outerSize,
        height: outerSize,
        child: Stack(
          alignment: Alignment.center,
          children: [
            // ── Recording progress ring (video modes only) ─────────────
            if (!isPhoto)
              AnimatedBuilder(
                animation: _captureButtonAnim,
                builder: (context, _) {
                  return CustomPaint(
                    size: const Size(outerSize, outerSize),
                    painter: _ARSProgressPainter(
                      progress: _recordingProgress,
                      strokeWidth: 4.5,
                    ),
                  );
                },
              ),

            // ── Outer white ring (always visible when idle) ────────────
            if (!_isRecording)
              Container(
                width: outerSize - 4,
                height: outerSize - 4,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  border: Border.all(
                    color: Colors.white,
                    width: isPhoto ? 4 : 3,
                  ),
                ),
              ),

            // ── Inner button: white circle → red square on record ──────
            AnimatedContainer(
              duration: const Duration(milliseconds: 250),
              curve: Curves.easeInOut,
              width: _isRecording ? 28 : innerSize,
              height: _isRecording ? 28 : innerSize,
              decoration: BoxDecoration(
                color: isPhoto
                    ? Colors.white
                    : (_isCountingDown
                          ? Colors.orange
                          : (_isRecording
                                ? const Color(0xFFFF2D55)
                                : Colors.white)),
                borderRadius: BorderRadius.circular(
                  _isRecording ? 7.0 : innerSize / 2,
                ),
              ),
              child: _isCountingDown
                  ? const Icon(Icons.close, color: Colors.white, size: 18)
                  : null,
            ),

            // ── Pulse ring while recording ─────────────────────────────
            if (_isRecording && !isPhoto)
              TweenAnimationBuilder<double>(
                tween: Tween(begin: 0.9, end: 1.1),
                duration: const Duration(milliseconds: 700),
                curve: Curves.easeInOut,
                builder: (context, scale, _) {
                  return Transform.scale(
                    scale: scale,
                    child: Container(
                      width: outerSize - 2,
                      height: outerSize - 2,
                      decoration: BoxDecoration(
                        shape: BoxShape.circle,
                        border: Border.all(
                          color: const Color(0xFFFF2D55).withAlpha(80),
                          width: 2,
                        ),
                      ),
                    ),
                  );
                },
              ),
          ],
        ),
      ),
    );
  }

  // ── Bottom tabs: LIVE | POST ──────────────────────────────────────────────

  Widget _buildBottomTabs() {
    return Row(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        _ARSBottomTab(
          label: 'LIVE',
          isActive: _activeTab == BottomTab.live,
          onTap: () {
            if (_isRecording) return;
            setState(() => _activeTab = BottomTab.live);
          },
        ),
        const SizedBox(width: 48),
        _ARSBottomTab(
          label: 'POST',
          isActive: _activeTab == BottomTab.post,
          onTap: () {
            if (_isRecording) return;
            setState(() => _activeTab = BottomTab.post);
          },
        ),
      ],
    );
  }

  // ── ARS-style Effects Panel (slide-up modal) ─────────────────────────────

  Widget _buildEffectsPanel() {
    return Positioned.fill(
      child: GestureDetector(
        onTap: _toggleEffectsPanel,
        child: AnimatedBuilder(
          animation: _effectsPanelAnim,
          builder: (context, child) {
            return Container(
              color: Colors.black.withAlpha(
                (180 * _effectsPanelAnim.value).round(),
              ),
              child: child,
            );
          },
          child: Column(
            mainAxisAlignment: MainAxisAlignment.end,
            children: [
              // Tap-through area above panel
              Expanded(child: GestureDetector(onTap: _toggleEffectsPanel)),
              // Panel itself — stop tap propagation
              GestureDetector(
                onTap: () {}, // absorb taps so panel doesn't close
                child: AnimatedBuilder(
                  animation: _effectsPanelAnim,
                  builder: (context, child) {
                    final slide = 1.0 - _effectsPanelAnim.value;
                    return Transform.translate(
                      offset: Offset(0, slide * 300),
                      child: child,
                    );
                  },
                  child: Container(
                    decoration: BoxDecoration(
                      color: const Color(0xFF111111).withAlpha(240),
                      borderRadius: const BorderRadius.vertical(
                        top: Radius.circular(20),
                      ),
                    ),
                    child: Column(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        // Handle bar
                        Padding(
                          padding: const EdgeInsets.only(top: 10, bottom: 4),
                          child: Container(
                            width: 40,
                            height: 4,
                            decoration: BoxDecoration(
                              color: Colors.white24,
                              borderRadius: BorderRadius.circular(2),
                            ),
                          ),
                        ),
                        // Header
                        Padding(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 16,
                            vertical: 8,
                          ),
                          child: Row(
                            children: [
                              Text(
                                'Effects',
                                style: GoogleFonts.manrope(
                                  fontSize: 16,
                                  fontWeight: FontWeight.w700,
                                  color: Colors.white,
                                ),
                              ),
                              const Spacer(),
                              if (_selectedEffectIndex > 0)
                                GestureDetector(
                                  onTap: () {
                                    setState(() => _selectedEffectIndex = 0);
                                    HapticFeedback.selectionClick();
                                  },
                                  child: Container(
                                    padding: const EdgeInsets.symmetric(
                                      horizontal: 12,
                                      vertical: 5,
                                    ),
                                    decoration: BoxDecoration(
                                      color: Colors.white12,
                                      borderRadius: BorderRadius.circular(12),
                                    ),
                                    child: Text(
                                      'Clear',
                                      style: GoogleFonts.manrope(
                                        fontSize: 12,
                                        fontWeight: FontWeight.w600,
                                        color: Colors.white70,
                                      ),
                                    ),
                                  ),
                                ),
                              const SizedBox(width: 8),
                              GestureDetector(
                                onTap: _toggleEffectsPanel,
                                child: const Icon(
                                  Icons.close,
                                  color: Colors.white70,
                                  size: 22,
                                ),
                              ),
                            ],
                          ),
                        ),
                        // Effects grid — 2 rows, horizontal scroll
                        SizedBox(
                          height: 200,
                          child: ListView.builder(
                            scrollDirection: Axis.horizontal,
                            padding: const EdgeInsets.symmetric(
                              horizontal: 12,
                              vertical: 8,
                            ),
                            itemCount: kEffects.length,
                            itemBuilder: (context, index) {
                              return _buildEffectItem(index);
                            },
                          ),
                        ),
                        const SizedBox(height: 16),
                      ],
                    ),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildEffectItem(int index) {
    final effect = kEffects[index];
    final isSelected = _selectedEffectIndex == index;

    return GestureDetector(
      onTap: () => _selectEffect(index),
      child: Container(
        width: 72,
        margin: const EdgeInsets.symmetric(horizontal: 6),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            AnimatedContainer(
              duration: const Duration(milliseconds: 200),
              width: 60,
              height: 60,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                gradient: isSelected
                    ? const LinearGradient(
                        colors: [Color(0xFFFF2D55), Color(0xFFFF6B35)],
                        begin: Alignment.topLeft,
                        end: Alignment.bottomRight,
                      )
                    : null,
                color: isSelected ? null : effect.color.withAlpha(60),
                border: Border.all(
                  color: isSelected
                      ? const Color(0xFFFF2D55)
                      : effect.color.withAlpha(120),
                  width: isSelected ? 2.5 : 1.5,
                ),
                boxShadow: isSelected
                    ? [
                        BoxShadow(
                          color: const Color(0xFFFF2D55).withAlpha(100),
                          blurRadius: 10,
                          spreadRadius: 2,
                        ),
                      ]
                    : null,
              ),
              child: Icon(
                effect.icon,
                color: isSelected ? Colors.white : effect.color,
                size: 26,
              ),
            ),
            const SizedBox(height: 6),
            Text(
              effect.name,
              textAlign: TextAlign.center,
              maxLines: 2,
              overflow: TextOverflow.ellipsis,
              style: GoogleFonts.manrope(
                fontSize: 10,
                fontWeight: isSelected ? FontWeight.w700 : FontWeight.w400,
                color: isSelected ? Colors.white : Colors.white60,
                height: 1.2,
              ),
            ),
          ],
        ),
      ),
    );
  }

  // ── Timer picker overlay ──────────────────────────────────────────────────

  Widget _buildTimerPickerOverlay() {
    return Positioned.fill(
      child: GestureDetector(
        onTap: () => setState(() => _showTimerPicker = false),
        child: Container(
          color: Colors.black.withAlpha(120),
          child: Center(
            child: Container(
              margin: const EdgeInsets.symmetric(horizontal: 48),
              padding: const EdgeInsets.symmetric(vertical: 20, horizontal: 24),
              decoration: BoxDecoration(
                color: Colors.black.withAlpha(220),
                borderRadius: BorderRadius.circular(20),
                border: Border.all(color: Colors.white24, width: 1),
              ),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Text(
                    'Timer',
                    style: GoogleFonts.manrope(
                      fontSize: 16,
                      fontWeight: FontWeight.w700,
                      color: Colors.white,
                    ),
                  ),
                  const SizedBox(height: 16),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                    children: [
                      _TimerOption(
                        label: 'Off',
                        selected: _timerSeconds == 0,
                        onTap: () => _selectTimer(0),
                      ),
                      _TimerOption(
                        label: '3s',
                        selected: _timerSeconds == 3,
                        onTap: () => _selectTimer(3),
                      ),
                      _TimerOption(
                        label: '6s',
                        selected: _timerSeconds == 6,
                        onTap: () => _selectTimer(6),
                      ),
                      _TimerOption(
                        label: '10s',
                        selected: _timerSeconds == 10,
                        onTap: () => _selectTimer(10),
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }

  // ── Countdown overlay ─────────────────────────────────────────────────────

  Widget _buildCountdownOverlay() {
    return Positioned.fill(
      child: GestureDetector(
        onTap: _cancelCountdown,
        child: Container(
          color: Colors.black.withAlpha(80),
          child: Center(
            child: AnimatedBuilder(
              animation: _countdownAnim,
              builder: (context, child) {
                final scale = 1.0 + (0.3 * (1.0 - _countdownAnim.value));
                final opacity = _countdownAnim.value < 0.1
                    ? _countdownAnim.value * 10
                    : 1.0;
                return Transform.scale(
                  scale: scale,
                  child: Opacity(
                    opacity: opacity.clamp(0.0, 1.0),
                    child: child,
                  ),
                );
              },
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  ShaderMask(
                    shaderCallback: (b) =>
                        AppTheme.primaryGradient.createShader(b),
                    child: Text(
                      '$_countdownValue',
                      style: GoogleFonts.manrope(
                        fontSize: 120,
                        fontWeight: FontWeight.w900,
                        color: Colors.white,
                      ),
                    ),
                  ),
                  Text(
                    'Tap to cancel',
                    style: GoogleFonts.manrope(
                      fontSize: 14,
                      color: Colors.white70,
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }

  // ── Recording indicator ───────────────────────────────────────────────────

  Widget _buildRecordingIndicator() {
    return Positioned(
      top: 0,
      left: 0,
      right: 0,
      child: SafeArea(
        child: Padding(
          padding: const EdgeInsets.only(top: 56),
          child: Center(
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 6),
              decoration: BoxDecoration(
                color: const Color(0xFFFF2D55).withAlpha(200),
                borderRadius: BorderRadius.circular(20),
              ),
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Container(
                    width: 8,
                    height: 8,
                    decoration: const BoxDecoration(
                      color: Colors.white,
                      shape: BoxShape.circle,
                    ),
                  ),
                  const SizedBox(width: 6),
                  Text(
                    _recordingTimeDisplay,
                    style: GoogleFonts.manrope(
                      fontSize: 13,
                      fontWeight: FontWeight.w700,
                      color: Colors.white,
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}

// ─── Latest Gallery Thumbnail Widget ─────────────────────────────────────────

class _LatestGalleryThumbnail extends StatefulWidget {
  const _LatestGalleryThumbnail();

  @override
  State<_LatestGalleryThumbnail> createState() =>
      _LatestGalleryThumbnailState();
}

class _LatestGalleryThumbnailState extends State<_LatestGalleryThumbnail> {
  Uint8List? _thumbnail;
  bool _loaded = false;

  @override
  void initState() {
    super.initState();
    _loadLatestThumbnail();
  }

  Future<void> _loadLatestThumbnail() async {
    if (kIsWeb) {
      if (mounted) setState(() => _loaded = true);
      return;
    }
    try {
      final ps = await PhotoManager.requestPermissionExtend();
      if (ps != PermissionState.authorized && ps != PermissionState.limited) {
        if (mounted) setState(() => _loaded = true);
        return;
      }
      final paths = await PhotoManager.getAssetPathList(
        type: RequestType.common,
        filterOption: FilterOptionGroup(
          orders: [
            const OrderOption(type: OrderOptionType.createDate, asc: false),
          ],
        ),
      );
      if (paths.isEmpty) {
        if (mounted) setState(() => _loaded = true);
        return;
      }
      final assets = await paths.first.getAssetListPaged(page: 0, size: 1);
      if (assets.isEmpty) {
        if (mounted) setState(() => _loaded = true);
        return;
      }
      final thumb = await assets.first.thumbnailDataWithSize(
        const ThumbnailSize(200, 200),
        quality: 80,
      );
      if (mounted) {
        setState(() {
          _thumbnail = thumb;
          _loaded = true;
        });
      }
    } catch (_) {
      if (mounted) setState(() => _loaded = true);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      width: 54,
      height: 54,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        color: Colors.grey.shade800,
        border: Border.all(color: Colors.white, width: 2.5),
      ),
      child: ClipOval(
        child: _thumbnail != null
            ? Image.memory(
                _thumbnail!,
                fit: BoxFit.cover,
                gaplessPlayback: true,
              )
            : !_loaded
            ? const Center(
                child: SizedBox(
                  width: 18,
                  height: 18,
                  child: CircularProgressIndicator(
                    color: Colors.white54,
                    strokeWidth: 2,
                  ),
                ),
              )
            : const Icon(
                Icons.photo_library_rounded,
                color: Colors.white54,
                size: 24,
              ),
      ),
    );
  }
}

// ─── ARS Publish Screen ───────────────────────────────────────────────────────

class ARSPublishScreen extends StatefulWidget {
  final XFile mediaFile;
  final bool isVideo;
  final Uint8List? thumbnailBytes;

  const ARSPublishScreen({
    super.key,
    required this.mediaFile,
    required this.isVideo,
    this.thumbnailBytes,
  });

  @override
  State<ARSPublishScreen> createState() => _ARSPublishScreenState();
}

class _ARSPublishScreenState extends State<ARSPublishScreen> {
  final TextEditingController _descController = TextEditingController();
  Uint8List? _previewBytes;
  bool _isLoadingPreview = false;
  bool _isPosting = false;

  @override
  void initState() {
    super.initState();
    if (widget.thumbnailBytes != null) {
      _previewBytes = widget.thumbnailBytes;
    } else if (!widget.isVideo) {
      _loadImagePreview();
    }
  }

  Future<void> _loadImagePreview() async {
    setState(() => _isLoadingPreview = true);
    try {
      final bytes = await widget.mediaFile.readAsBytes();
      if (mounted) setState(() => _previewBytes = bytes);
    } catch (_) {}
    if (mounted) setState(() => _isLoadingPreview = false);
  }

  Future<void> _handlePost() async {
    if (_isPosting) return;
    setState(() => _isPosting = true);

    try {
      // Show loading indicator
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Compressing video...'),
          duration: Duration(seconds: 2),
        ),
      );

      String filePath = widget.mediaFile.path;

      // Compress video to 720p if it's a video
      if (widget.isVideo) {
        final compressionService = ARSVideoCompressionService();
        final compressedFile = await compressionService.compressTo720p(
          File(widget.mediaFile.path),
        );
        if (compressedFile != null) {
          filePath = compressedFile.path;
          if (mounted) {
            ScaffoldMessenger.of(context).showSnackBar(
              const SnackBar(
                content: Text('Uploading...'),
                duration: Duration(seconds: 2),
              ),
            );
          }
        }
      }

      await ApiService.instance.uploadVideo(
        filePath: filePath,
        description: _descController.text.trim().isNotEmpty
            ? _descController.text.trim()
            : 'ARS Nepal post',
        privacy: 'public',
        allowComments: true,
      );

      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Post published successfully!'),
            backgroundColor: Colors.green,
          ),
        );
        Navigator.of(context).popUntil((route) => route.isFirst);
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Failed to publish: ${e.toString()}'),
            backgroundColor: Colors.red,
          ),
        );
        setState(() => _isPosting = false);
      }
    }
  }

  @override
  void dispose() {
    _descController.dispose();
    super.dispose();
  }

  Widget _buildPreviewThumbnail() {
    return Container(
      width: 120,
      height: 160,
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(8),
        color: const Color(0xFF1A1A1A),
      ),
      child: ClipRRect(
        borderRadius: BorderRadius.circular(8),
        child: Stack(
          fit: StackFit.expand,
          children: [
            _previewBytes != null
                ? Image.memory(
                    _previewBytes!,
                    fit: BoxFit.cover,
                    gaplessPlayback: true,
                  )
                : _isLoadingPreview
                ? const Center(
                    child: CircularProgressIndicator(
                      color: AppTheme.primary,
                      strokeWidth: 2,
                    ),
                  )
                : Container(
                    color: const Color(0xFF2A2A2A),
                    child: const Icon(
                      Icons.image_rounded,
                      color: Colors.grey,
                      size: 40,
                    ),
                  ),
            // "Preview" label at top
            Positioned(
              top: 0,
              left: 0,
              right: 0,
              child: Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 6),
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.topCenter,
                    end: Alignment.bottomCenter,
                    colors: [Colors.black.withAlpha(160), Colors.transparent],
                  ),
                ),
                child: Text(
                  'Preview',
                  style: GoogleFonts.inter(
                    fontSize: 13,
                    fontWeight: FontWeight.w700,
                    color: Colors.white,
                  ),
                ),
              ),
            ),
            // "Edit cover" at bottom
            Positioned(
              bottom: 0,
              left: 0,
              right: 0,
              child: Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 8),
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.bottomCenter,
                    end: Alignment.topCenter,
                    colors: [Colors.black.withAlpha(200), Colors.transparent],
                  ),
                ),
                child: Text(
                  'Edit cover',
                  textAlign: TextAlign.center,
                  style: GoogleFonts.inter(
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
  }

  Widget _buildOptionRow({
    required IconData icon,
    required String label,
    VoidCallback? onTap,
  }) {
    return GestureDetector(
      onTap: onTap ?? () {},
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 16),
        decoration: const BoxDecoration(
          border: Border(
            bottom: BorderSide(color: Color(0xFF2A2A2A), width: 0.8),
          ),
        ),
        child: Row(
          children: [
            Icon(icon, size: 22, color: Colors.white),
            const SizedBox(width: 14),
            Expanded(
              child: Text(
                label,
                style: GoogleFonts.inter(
                  fontSize: 15,
                  fontWeight: FontWeight.w500,
                  color: Colors.white,
                ),
              ),
            ),
            const Icon(
              Icons.chevron_right_rounded,
              color: Colors.white54,
              size: 22,
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.black,
      body: Column(
        children: [
          // Top bar — back arrow only, no title
          SafeArea(
            bottom: false,
            child: Container(
              height: 52,
              padding: const EdgeInsets.symmetric(horizontal: 16),
              child: Row(
                children: [
                  GestureDetector(
                    onTap: () => Navigator.of(context).pop(),
                    child: const Icon(
                      Icons.arrow_back_ios_rounded,
                      color: Colors.white,
                      size: 22,
                    ),
                  ),
                ],
              ),
            ),
          ),

          // Scrollable content
          Expanded(
            child: SingleChildScrollView(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // Description + Preview row
                  Padding(
                    padding: const EdgeInsets.fromLTRB(16, 8, 16, 0),
                    child: Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        // Description text field
                        Expanded(
                          child: TextField(
                            controller: _descController,
                            maxLines: 7,
                            minLines: 7,
                            decoration: InputDecoration(
                              hintText: 'Add description...',
                              hintStyle: GoogleFonts.inter(
                                fontSize: 16,
                                color: Colors.white38,
                              ),
                              border: InputBorder.none,
                              contentPadding: EdgeInsets.zero,
                            ),
                            style: GoogleFonts.inter(
                              fontSize: 16,
                              color: Colors.white,
                            ),
                          ),
                        ),
                        const SizedBox(width: 12),
                        // Preview thumbnail
                        _buildPreviewThumbnail(),
                      ],
                    ),
                  ),

                  // Hashtags + Mention chips
                  Padding(
                    padding: const EdgeInsets.fromLTRB(16, 20, 16, 0),
                    child: Row(
                      children: [
                        GestureDetector(
                          onTap: () {},
                          child: Container(
                            padding: const EdgeInsets.symmetric(
                              horizontal: 16,
                              vertical: 10,
                            ),
                            decoration: BoxDecoration(
                              color: const Color(0xFF1C1C1C),
                              borderRadius: BorderRadius.circular(8),
                            ),
                            child: Row(
                              mainAxisSize: MainAxisSize.min,
                              children: [
                                Text(
                                  '#',
                                  style: GoogleFonts.inter(
                                    fontSize: 15,
                                    fontWeight: FontWeight.w700,
                                    color: Colors.white,
                                  ),
                                ),
                                const SizedBox(width: 6),
                                Text(
                                  'Hashtags',
                                  style: GoogleFonts.inter(
                                    fontSize: 15,
                                    fontWeight: FontWeight.w500,
                                    color: Colors.white,
                                  ),
                                ),
                              ],
                            ),
                          ),
                        ),
                        const SizedBox(width: 10),
                        GestureDetector(
                          onTap: () {},
                          child: Container(
                            padding: const EdgeInsets.symmetric(
                              horizontal: 16,
                              vertical: 10,
                            ),
                            decoration: BoxDecoration(
                              color: const Color(0xFF1C1C1C),
                              borderRadius: BorderRadius.circular(8),
                            ),
                            child: Row(
                              mainAxisSize: MainAxisSize.min,
                              children: [
                                Text(
                                  '@',
                                  style: GoogleFonts.inter(
                                    fontSize: 15,
                                    fontWeight: FontWeight.w700,
                                    color: Colors.white,
                                  ),
                                ),
                                const SizedBox(width: 6),
                                Text(
                                  'Mention',
                                  style: GoogleFonts.inter(
                                    fontSize: 15,
                                    fontWeight: FontWeight.w500,
                                    color: Colors.white,
                                  ),
                                ),
                              ],
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),

                  const SizedBox(height: 20),
                  const Divider(height: 1, color: Color(0xFF2A2A2A)),
                  const SizedBox(height: 8),

                  // Options list
                  _buildOptionRow(
                    icon: Icons.star_border_rounded,
                    label: 'Content disclosure and ads',
                  ),
                  _buildOptionRow(
                    icon: Icons.add_box_outlined,
                    label: 'Add link',
                  ),
                  _buildOptionRow(
                    icon: Icons.public_rounded,
                    label: 'Everyone can view this post',
                  ),
                  _buildOptionRow(
                    icon: Icons.settings_outlined,
                    label: 'More options',
                  ),
                  _buildOptionRow(icon: Icons.reply_rounded, label: 'Share to'),

                  const SizedBox(height: 80),
                ],
              ),
            ),
          ),

          // Bottom buttons: Drafts + Post
          SafeArea(
            top: false,
            child: Container(
              padding: const EdgeInsets.fromLTRB(16, 12, 16, 16),
              color: Colors.black,
              child: Row(
                children: [
                  // Drafts button — dark rounded
                  Expanded(
                    child: GestureDetector(
                      onTap: () async {
                        final draft = DraftModel(
                          id: DateTime.now().millisecondsSinceEpoch.toString(),
                          description: _descController.text,
                          filePath: widget.mediaFile.path,
                          isVideo: widget.isVideo,
                          savedAt: DateTime.now(),
                        );
                        await DraftService.saveDraft(draft);
                        if (mounted) {
                          ScaffoldMessenger.of(context).showSnackBar(
                            SnackBar(
                              content: Text(
                                'Saved to drafts',
                                style: GoogleFonts.inter(
                                  fontSize: 14,
                                  color: Colors.white,
                                ),
                              ),
                              backgroundColor: Colors.black87,
                              duration: const Duration(seconds: 2),
                              behavior: SnackBarBehavior.floating,
                            ),
                          );
                          Navigator.of(
                            context,
                          ).popUntil((route) => route.isFirst);
                        }
                      },
                      child: Container(
                        height: 52,
                        decoration: BoxDecoration(
                          color: const Color(0xFF1C1C1C),
                          borderRadius: BorderRadius.circular(30),
                        ),
                        child: Row(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            const Icon(
                              Icons.save_outlined,
                              color: Colors.white,
                              size: 18,
                            ),
                            const SizedBox(width: 8),
                            Text(
                              'Drafts',
                              style: GoogleFonts.inter(
                                fontSize: 16,
                                fontWeight: FontWeight.w700,
                                color: Colors.white,
                              ),
                            ),
                          ],
                        ),
                      ),
                    ),
                  ),
                  const SizedBox(width: 12),
                  // Post button — pink-to-red gradient with upload arrow
                  Expanded(
                    child: GestureDetector(
                      onTap: _handlePost,
                      child: Container(
                        height: 52,
                        decoration: BoxDecoration(
                          gradient: const LinearGradient(
                            colors: [Color(0xFFFF2D55), Color(0xFFFF6B35)],
                            begin: Alignment.centerLeft,
                            end: Alignment.centerRight,
                          ),
                          borderRadius: BorderRadius.circular(30),
                        ),
                        child: Row(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            if (_isPosting)
                              const SizedBox(
                                width: 20,
                                height: 20,
                                child: CircularProgressIndicator(
                                  color: Colors.white,
                                  strokeWidth: 2,
                                ),
                              )
                            else ...[
                              const Icon(
                                Icons.arrow_upward_rounded,
                                color: Colors.white,
                                size: 20,
                              ),
                              const SizedBox(width: 8),
                            ],
                            Text(
                              _isPosting ? 'Posting...' : 'Post',
                              style: GoogleFonts.inter(
                                fontSize: 16,
                                fontWeight: FontWeight.w700,
                                color: Colors.white,
                              ),
                            ),
                          ],
                        ),
                      ),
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
}

// ─── ARS Bottom Tab ───────────────────────────────────────────────────────────

class _ARSBottomTab extends StatelessWidget {
  final String label;
  final bool isActive;
  final VoidCallback onTap;

  const _ARSBottomTab({
    required this.label,
    required this.isActive,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          AnimatedDefaultTextStyle(
            duration: const Duration(milliseconds: 200),
            style: GoogleFonts.manrope(
              fontSize: isActive ? 16 : 14,
              fontWeight: isActive ? FontWeight.w800 : FontWeight.w500,
              color: isActive ? Colors.white : Colors.white54,
              letterSpacing: 1.0,
            ),
            child: Text(label),
          ),
          const SizedBox(height: 5),
          AnimatedContainer(
            duration: const Duration(milliseconds: 200),
            curve: Curves.easeOut,
            width: isActive ? 28 : 0,
            height: isActive ? 3 : 0,
            decoration: BoxDecoration(
              color: Colors.white,
              borderRadius: BorderRadius.circular(2),
            ),
          ),
        ],
      ),
    );
  }
}

// ─── Timer Option ─────────────────────────────────────────────────────────────

class _TimerOption extends StatelessWidget {
  final String label;
  final bool selected;
  final VoidCallback onTap;

  const _TimerOption({
    required this.label,
    required this.selected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 200),
        width: 56,
        height: 56,
        decoration: BoxDecoration(
          shape: BoxShape.circle,
          color: selected ? AppTheme.primary : Colors.white12,
          border: Border.all(
            color: selected ? AppTheme.primary : Colors.white30,
            width: 2,
          ),
        ),
        child: Center(
          child: Text(
            label,
            style: GoogleFonts.manrope(
              fontSize: 13,
              fontWeight: FontWeight.w700,
              color: Colors.white,
            ),
          ),
        ),
      ),
    );
  }
}

// ─── Side Tool Button ─────────────────────────────────────────────────────────

class _SideToolButton extends StatelessWidget {
  final IconData icon;
  final VoidCallback onTap;
  final bool badge;

  const _SideToolButton({
    required this.icon,
    required this.onTap,
    this.badge = false,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: Stack(
        clipBehavior: Clip.none,
        children: [
          Icon(icon, color: Colors.white, size: 28),
          if (badge)
            Positioned(
              right: -4,
              bottom: -4,
              child: Container(
                width: 14,
                height: 14,
                decoration: const BoxDecoration(
                  color: AppTheme.primary,
                  shape: BoxShape.circle,
                ),
                child: const Icon(Icons.check, color: Colors.white, size: 9),
              ),
            ),
        ],
      ),
    );
  }
}

// ─── Preview Video Screen ─────────────────────────────────────────────────────

class PreviewVideoScreen extends StatefulWidget {
  final XFile videoFile;
  final bool? forceIsVideo;
  final double mediaAspectRatio;
  final int mediaWidth;
  final int mediaHeight;

  const PreviewVideoScreen({
    super.key,
    required this.videoFile,
    this.forceIsVideo,
    this.mediaAspectRatio = 0.0,
    this.mediaWidth = 0,
    this.mediaHeight = 0,
  });

  @override
  State<PreviewVideoScreen> createState() => _PreviewVideoScreenState();
}

class _PreviewVideoScreenState extends State<PreviewVideoScreen> {
  VideoPlayerController? _videoController;
  bool _isVideoInitialized = false;

  bool _isVideo = false;
  bool _isPlaying = false;
  Uint8List? _imageBytes;
  bool _isLoadingImage = false;

  double _resolvedAspectRatio = 0.0;

  @override
  void initState() {
    super.initState();
    _resolvedAspectRatio = widget.mediaAspectRatio;
    _initMedia();
    WakeLockService.enable();
  }

  void _initMedia() {
    if (widget.forceIsVideo != null) {
      _isVideo = widget.forceIsVideo!;
    } else {
      final mimeType = widget.videoFile.mimeType?.toLowerCase() ?? '';
      if (mimeType.startsWith('video/')) {
        _isVideo = true;
      } else if (mimeType.startsWith('image/')) {
        _isVideo = false;
      } else {
        final path = widget.videoFile.path.toLowerCase();
        _isVideo =
            path.endsWith('.mp4') ||
            path.endsWith('.mov') ||
            path.endsWith('.avi') ||
            path.endsWith('.mkv') ||
            path.endsWith('.webm') ||
            path.endsWith('.m4v') ||
            path.contains('video');
      }
    }

    if (_isVideo) {
      if (kIsWeb) {
        _initVideoPlayerWeb();
      } else {
        _initVideoPlayer();
      }
    } else {
      _loadImageBytes();
    }
  }

  Future<void> _loadImageBytes() async {
    if (mounted) setState(() => _isLoadingImage = true);
    try {
      final bytes = await widget.videoFile.readAsBytes();
      if (mounted) {
        if (_resolvedAspectRatio <= 0 && bytes.isNotEmpty) {
          _resolvedAspectRatio = await _detectImageAspectRatio(bytes);
        }
        setState(() {
          _imageBytes = bytes;
          _isLoadingImage = false;
        });
      }
    } catch (e) {
      if (mounted) setState(() => _isLoadingImage = false);
    }
  }

  Future<double> _detectImageAspectRatio(Uint8List bytes) async {
    try {
      final codec = await ui.instantiateImageCodec(bytes);
      final frame = await codec.getNextFrame();
      final img = frame.image;
      final ratio = img.width / img.height;
      img.dispose();
      return ratio > 0 ? ratio : 1.0;
    } catch (_) {
      return 1.0;
    }
  }

  Future<void> _initVideoPlayerWeb() async {
    try {
      final controller = VideoPlayerController.networkUrl(
        Uri.parse(widget.videoFile.path),
      );
      _videoController = controller;
      await controller.initialize();
      if (_resolvedAspectRatio <= 0) {
        final size = controller.value.size;
        if (size.width > 0 && size.height > 0) {
          _resolvedAspectRatio = size.width / size.height;
        }
      }
      await controller.setLooping(true);
      await controller.play();
      if (mounted) {
        setState(() {
          _isVideoInitialized = true;
          _isPlaying = true;
        });
      }
    } catch (e) {
      if (mounted) setState(() => _isVideoInitialized = false);
    }
  }

  Future<void> _initVideoPlayer() async {
    try {
      final controller = VideoPlayerController.file(
        File(widget.videoFile.path),
      );
      _videoController = controller;
      await controller.initialize();
      if (_resolvedAspectRatio <= 0) {
        final size = controller.value.size;
        if (size.width > 0 && size.height > 0) {
          _resolvedAspectRatio = size.width / size.height;
        }
      }
      await controller.setLooping(true);
      await controller.play();
      if (mounted) {
        setState(() {
          _isVideoInitialized = true;
          _isPlaying = true;
        });
      }
    } catch (e) {
      if (mounted) setState(() => _isVideoInitialized = false);
    }
  }

  void _togglePlayPause() {
    if (_videoController == null) return;
    if (_isPlaying) {
      _videoController!.pause();
      WakeLockService.disable();
    } else {
      _videoController!.play();
      WakeLockService.enable();
    }
    setState(() => _isPlaying = !_isPlaying);
  }

  @override
  void dispose() {
    _videoController?.dispose();
    WakeLockService.disable();
    super.dispose();
  }

  Widget _buildMediaBackground() {
    if (_isVideo) {
      if (_isVideoInitialized && _videoController != null) {
        final videoSize = _videoController!.value.size;
        final videoAspect = videoSize.width > 0 && videoSize.height > 0
            ? videoSize.width / videoSize.height
            : (_resolvedAspectRatio > 0 ? _resolvedAspectRatio : 9.0 / 16.0);

        return GestureDetector(
          onTap: _togglePlayPause,
          child: LayoutBuilder(
            builder: (context, constraints) {
              final screenW = constraints.maxWidth;
              final screenH = constraints.maxHeight;
              final screenAspect = screenW / screenH;

              double w, h;
              // For portrait/tall video (aspect < 1), fill width and let height overflow
              if (videoAspect <= screenAspect) {
                // Taller than screen ratio — fill width
                w = screenW;
                h = w / videoAspect;
              } else {
                // Wider than screen ratio — fill height
                h = screenH;
                w = h * videoAspect;
              }

              return Container(
                color: Colors.black,
                child: Center(
                  child: SizedBox(
                    width: w,
                    height: h,
                    child: VideoPlayer(_videoController!),
                  ),
                ),
              );
            },
          ),
        );
      }
      return const Center(
        child: CircularProgressIndicator(color: AppTheme.primary),
      );
    } else {
      if (_isLoadingImage) {
        return const Center(
          child: CircularProgressIndicator(color: AppTheme.primary),
        );
      }
      if (_imageBytes != null) {
        return LayoutBuilder(
          builder: (context, constraints) {
            final screenW = constraints.maxWidth;
            final screenH = constraints.maxHeight;

            if (_resolvedAspectRatio > 0) {
              final screenAspect = screenW / screenH;
              double w, h;
              if (_resolvedAspectRatio <= screenAspect) {
                // Portrait/tall image — fill width
                w = screenW;
                h = w / _resolvedAspectRatio;
              } else {
                // Landscape image — fill height
                h = screenH;
                w = h * _resolvedAspectRatio;
              }
              return Container(
                color: Colors.black,
                child: Center(
                  child: SizedBox(
                    width: w,
                    height: h,
                    child: InteractiveViewer(
                      minScale: 1.0,
                      maxScale: 4.0,
                      child: Image.memory(
                        _imageBytes!,
                        fit: BoxFit.fill,
                        gaplessPlayback: true,
                        errorBuilder: (context, error, stackTrace) => Container(
                          color: Colors.black,
                          child: const Center(
                            child: Icon(
                              Icons.broken_image_rounded,
                              color: Colors.white54,
                              size: 64,
                            ),
                          ),
                        ),
                      ),
                    ),
                  ),
                ),
              );
            }

            return Container(
              color: Colors.black,
              child: InteractiveViewer(
                minScale: 1.0,
                maxScale: 4.0,
                child: Image.memory(
                  _imageBytes!,
                  width: screenW,
                  height: screenH,
                  fit: BoxFit.contain,
                  gaplessPlayback: true,
                  errorBuilder: (context, error, stackTrace) => Container(
                    color: Colors.black,
                    child: const Center(
                      child: Icon(
                        Icons.broken_image_rounded,
                        color: Colors.white54,
                        size: 64,
                      ),
                    ),
                  ),
                ),
              ),
            );
          },
        );
      }
      if (!kIsWeb) {
        return LayoutBuilder(
          builder: (context, constraints) {
            return Container(
              color: Colors.black,
              child: InteractiveViewer(
                minScale: 1.0,
                maxScale: 4.0,
                child: Image.file(
                  File(widget.videoFile.path),
                  width: constraints.maxWidth,
                  height: constraints.maxHeight,
                  fit: BoxFit.contain,
                  gaplessPlayback: true,
                  errorBuilder: (context, error, stackTrace) =>
                      Container(color: Colors.black),
                ),
              ),
            );
          },
        );
      }
      return Container(
        color: Colors.black,
        child: const Center(
          child: Icon(
            Icons.broken_image_rounded,
            color: Colors.white54,
            size: 64,
          ),
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.black,
      body: Stack(
        fit: StackFit.expand,
        children: [
          // ── Full-screen media layer ──────────────────────────────────────
          Positioned.fill(child: _buildMediaBackground()),

          // ── Play/pause overlay for video ─────────────────────────────────
          if (_isVideo && _isVideoInitialized)
            Positioned.fill(
              child: AnimatedOpacity(
                opacity: _isPlaying ? 0.0 : 1.0,
                duration: const Duration(milliseconds: 300),
                child: Center(
                  child: Container(
                    width: 72,
                    height: 72,
                    decoration: BoxDecoration(
                      color: Colors.black.withAlpha(140),
                      shape: BoxShape.circle,
                    ),
                    child: const Icon(
                      Icons.play_arrow_rounded,
                      color: Colors.white,
                      size: 44,
                    ),
                  ),
                ),
              ),
            ),

          // ── Top bar overlay ───────────────────────────────────────────────
          Positioned(
            top: 0,
            left: 0,
            right: 0,
            child: SafeArea(
              bottom: false,
              child: Padding(
                padding: const EdgeInsets.symmetric(
                  horizontal: 12,
                  vertical: 10,
                ),
                child: Row(
                  children: [
                    // Back button
                    GestureDetector(
                      onTap: () => Navigator.of(context).pop(),
                      child: Container(
                        width: 38,
                        height: 38,
                        decoration: BoxDecoration(
                          color: Colors.black.withAlpha(100),
                          shape: BoxShape.circle,
                        ),
                        child: const Icon(
                          Icons.arrow_back_rounded,
                          color: Colors.white,
                          size: 22,
                        ),
                      ),
                    ),
                    const SizedBox(width: 10),
                    // "Add sound" pill
                    Expanded(
                      child: GestureDetector(
                        onTap: () {},
                        child: Container(
                          height: 38,
                          decoration: BoxDecoration(
                            color: Colors.black.withAlpha(130),
                            borderRadius: BorderRadius.circular(20),
                            border: Border.all(
                              color: Colors.white.withAlpha(80),
                              width: 1,
                            ),
                          ),
                          child: Row(
                            mainAxisAlignment: MainAxisAlignment.center,
                            children: [
                              const Icon(
                                Icons.music_note_rounded,
                                color: Colors.white,
                                size: 16,
                              ),
                              const SizedBox(width: 6),
                              Text(
                                'Add sound',
                                style: GoogleFonts.manrope(
                                  fontSize: 13,
                                  fontWeight: FontWeight.w600,
                                  color: Colors.white,
                                ),
                              ),
                            ],
                          ),
                        ),
                      ),
                    ),
                    const SizedBox(width: 10),
                    // Settings icon
                    GestureDetector(
                      onTap: () {},
                      child: Container(
                        width: 38,
                        height: 38,
                        decoration: BoxDecoration(
                          color: Colors.black.withAlpha(100),
                          shape: BoxShape.circle,
                        ),
                        child: const Icon(
                          Icons.settings_rounded,
                          color: Colors.white,
                          size: 22,
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),

          // ── Right side controls overlay ───────────────────────────────────
          Positioned(
            right: 8,
            top: 0,
            bottom: 0,
            child: SafeArea(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  _buildSideControl(
                    icon: Icons.share_rounded,
                    label: '',
                    onTap: () {},
                  ),
                  const SizedBox(height: 4),
                  Container(width: 1, height: 16, color: Colors.white38),
                  const SizedBox(height: 4),
                  _buildSideControl(
                    icon: Icons.crop_rounded,
                    label: '',
                    onTap: () {},
                  ),
                  const SizedBox(height: 20),
                  _buildSideControl(
                    icon: Icons.play_circle_outline_rounded,
                    label: '',
                    onTap: _isVideo ? _togglePlayPause : () {},
                  ),
                  const SizedBox(height: 20),
                  _buildSideControl(
                    icon: Icons.text_fields_rounded,
                    label: 'Aa',
                    onTap: () {},
                    isText: true,
                  ),
                  const SizedBox(height: 20),
                  _buildSideControl(
                    icon: Icons.sentiment_satisfied_alt_rounded,
                    label: '',
                    onTap: () {},
                  ),
                  const SizedBox(height: 20),
                  _buildSideControl(
                    icon: Icons.auto_awesome_rounded,
                    label: '',
                    onTap: () {},
                  ),
                  const SizedBox(height: 20),
                  _buildSideControl(
                    icon: Icons.blur_circular_rounded,
                    label: '',
                    onTap: () {},
                  ),
                  const SizedBox(height: 20),
                  _buildSideControl(
                    icon: Icons.mic_rounded,
                    label: '',
                    onTap: () {},
                  ),
                  const SizedBox(height: 20),
                  _buildSideControl(
                    icon: Icons.keyboard_arrow_down_rounded,
                    label: '',
                    onTap: () {},
                  ),
                ],
              ),
            ),
          ),

          // ── Bottom overlay: AutoCut + Your Story + Next ───────────────────
          Positioned(
            bottom: 0,
            left: 0,
            right: 0,
            child: SafeArea(
              top: false,
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  // AutoCut button
                  GestureDetector(
                    onTap: () {},
                    child: Container(
                      margin: const EdgeInsets.only(bottom: 16),
                      padding: const EdgeInsets.symmetric(
                        horizontal: 20,
                        vertical: 10,
                      ),
                      decoration: BoxDecoration(
                        color: Colors.black.withAlpha(140),
                        borderRadius: BorderRadius.circular(24),
                        border: Border.all(
                          color: Colors.white.withAlpha(60),
                          width: 1,
                        ),
                      ),
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          const Icon(
                            Icons.auto_fix_high_rounded,
                            color: Colors.white,
                            size: 18,
                          ),
                          const SizedBox(width: 8),
                          Text(
                            'AutoCut',
                            style: GoogleFonts.manrope(
                              fontSize: 14,
                              fontWeight: FontWeight.w700,
                              color: Colors.white,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                  // Your Story + Next row
                  Padding(
                    padding: const EdgeInsets.fromLTRB(12, 0, 12, 16),
                    child: Row(
                      children: [
                        // Your Story button
                        Expanded(
                          child: GestureDetector(
                            onTap: () => Navigator.of(context).pop(),
                            child: Container(
                              height: 52,
                              decoration: BoxDecoration(
                                color: Colors.white,
                                borderRadius: BorderRadius.circular(28),
                              ),
                              child: Row(
                                mainAxisAlignment: MainAxisAlignment.center,
                                children: [
                                  Container(
                                    width: 32,
                                    height: 32,
                                    decoration: BoxDecoration(
                                      shape: BoxShape.circle,
                                      border: Border.all(
                                        color: AppTheme.primary,
                                        width: 2,
                                      ),
                                      color: Colors.grey.shade200,
                                    ),
                                    child: const Icon(
                                      Icons.person_rounded,
                                      color: Colors.grey,
                                      size: 18,
                                    ),
                                  ),
                                  const SizedBox(width: 8),
                                  Text(
                                    'Your Story',
                                    style: GoogleFonts.manrope(
                                      fontSize: 15,
                                      fontWeight: FontWeight.w700,
                                      color: Colors.black87,
                                    ),
                                  ),
                                ],
                              ),
                            ),
                          ),
                        ),
                        const SizedBox(width: 10),
                        // Next button
                        Expanded(
                          child: GestureDetector(
                            onTap: () {
                              Navigator.of(context).push(
                                MaterialPageRoute(
                                  builder: (_) => ARSPublishScreen(
                                    mediaFile: widget.videoFile,
                                    isVideo: _isVideo,
                                    thumbnailBytes: !_isVideo
                                        ? _imageBytes
                                        : null,
                                  ),
                                ),
                              );
                            },
                            child: Container(
                              height: 52,
                              decoration: BoxDecoration(
                                color: const Color(0xFFFF2D55),
                                borderRadius: BorderRadius.circular(28),
                              ),
                              child: Center(
                                child: Text(
                                  'Next',
                                  style: GoogleFonts.manrope(
                                    fontSize: 16,
                                    fontWeight: FontWeight.w700,
                                    color: Colors.white,
                                  ),
                                ),
                              ),
                            ),
                          ),
                        ),
                      ],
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

  Widget _buildSideControl({
    required IconData icon,
    required String label,
    required VoidCallback onTap,
    bool isText = false,
  }) {
    return GestureDetector(
      onTap: onTap,
      child: Container(
        width: 44,
        height: 44,
        decoration: BoxDecoration(
          color: Colors.black.withAlpha(100),
          shape: BoxShape.circle,
        ),
        child: Center(
          child: isText
              ? Text(
                  'Aa',
                  style: GoogleFonts.manrope(
                    fontSize: 15,
                    fontWeight: FontWeight.w700,
                    color: Colors.white,
                  ),
                )
              : Icon(icon, color: Colors.white, size: 22),
        ),
      ),
    );
  }
}
