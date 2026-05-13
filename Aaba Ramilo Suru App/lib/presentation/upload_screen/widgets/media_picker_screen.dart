import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:image_picker/image_picker.dart';

import '../../../theme/app_theme.dart';
import './media_picker_io.dart';

// Conditionally import photo_manager only on non-web platforms

// ─── Media Item Model ─────────────────────────────────────────────────────────

class MediaItem {
  final String id;
  final String path;
  final bool isVideo;
  final Duration? duration;
  final int width;
  final int height;
  Uint8List? thumbnail;
  final DateTime? createDateTime;

  MediaItem({
    required this.id,
    required this.path,
    required this.isVideo,
    this.duration,
    this.width = 0,
    this.height = 0,
    this.thumbnail,
    this.createDateTime,
  });

  double get aspectRatio {
    if (width <= 0 || height <= 0) return 1.0;
    return width / height;
  }

  XFile get xFile => XFile(path);
}

// ─── Media Filter Enum ────────────────────────────────────────────────────────

enum MediaFilter { all, videos, photos }

// ─── ARS-Style Media Picker Screen ───────────────────────────────────────────

class MediaPickerScreen extends StatefulWidget {
  const MediaPickerScreen({super.key});

  /// Show the picker as a fullscreen push route
  static Future<MediaPickerResult?> show(BuildContext context) async {
    return await Navigator.of(context).push<MediaPickerResult?>(
      PageRouteBuilder(
        opaque: true,
        transitionDuration: const Duration(milliseconds: 320),
        reverseTransitionDuration: const Duration(milliseconds: 240),
        pageBuilder: (context, animation, secondaryAnimation) =>
            const MediaPickerScreen(),
        transitionsBuilder: (context, animation, secondaryAnimation, child) {
          final curved = CurvedAnimation(
            parent: animation,
            curve: Curves.easeOutCubic,
            reverseCurve: Curves.easeInCubic,
          );
          return SlideTransition(
            position: Tween<Offset>(
              begin: const Offset(0, 1),
              end: Offset.zero,
            ).animate(curved),
            child: child,
          );
        },
      ),
    );
  }

  @override
  State<MediaPickerScreen> createState() => _MediaPickerScreenState();
}

/// Result returned from the media picker
class MediaPickerResult {
  final XFile file;
  final bool isVideo;
  final double aspectRatio;
  final int width;
  final int height;

  const MediaPickerResult({
    required this.file,
    required this.isVideo,
    required this.aspectRatio,
    this.width = 0,
    this.height = 0,
  });
}

class _MediaPickerScreenState extends State<MediaPickerScreen>
    with TickerProviderStateMixin {
  // ── State ─────────────────────────────────────────────────────────────────
  bool _permissionGranted = false;
  bool _permissionDenied = false;
  bool _isLoading = true;

  MediaFilter _activeFilter = MediaFilter.all;

  // Loaded media items
  final List<MediaItem> _allItems = [];
  List<MediaItem> _filteredItems = [];

  // Albums
  List<AlbumInfo> _albums = [];
  AlbumInfo? _currentAlbum;
  bool _showAlbumDropdown = false;

  // Selection — single select only (ARS style)
  MediaItem? _selectedItem;

  // Pagination
  final ScrollController _scrollController = ScrollController();
  bool _isLoadingMore = false;
  bool _hasMore = true;
  int _currentPage = 0;
  static const int _pageSize = 40;

  late AnimationController _dropdownAnim;

  @override
  void initState() {
    super.initState();
    _dropdownAnim = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 220),
    );
    _scrollController.addListener(_onScroll);
    _requestPermissionAndLoad();
  }

  @override
  void dispose() {
    _dropdownAnim.dispose();
    _scrollController.dispose();
    super.dispose();
  }

  void _onScroll() {
    if (_scrollController.position.pixels >=
        _scrollController.position.maxScrollExtent - 400) {
      _loadMoreItems();
    }
  }

  // ── Permission ────────────────────────────────────────────────────────────

  Future<void> _requestPermissionAndLoad() async {
    if (kIsWeb) {
      setState(() {
        _permissionGranted = true;
        _isLoading = false;
      });
      return;
    }

    final granted = await MediaAccessHelper.requestPermission();
    if (granted) {
      setState(() => _permissionGranted = true);
      await _loadAlbums();
    } else {
      setState(() {
        _permissionDenied = true;
        _isLoading = false;
      });
    }
  }

  // ── Album Loading ─────────────────────────────────────────────────────────

  Future<void> _loadAlbums() async {
    if (kIsWeb) return;
    try {
      final albums = await MediaAccessHelper.loadAlbums();
      if (mounted) {
        setState(() {
          _albums = albums;
          _currentAlbum = albums.isNotEmpty ? albums.first : null;
        });
        await _loadFirstPage();
      }
    } catch (e) {
      if (mounted) setState(() => _isLoading = false);
    }
  }

  // ── Media Loading ─────────────────────────────────────────────────────────

  Future<void> _loadFirstPage() async {
    setState(() {
      _isLoading = true;
      _allItems.clear();
      _filteredItems.clear();
      _currentPage = 0;
      _hasMore = true;
      _selectedItem = null;
    });

    await _loadPage(0);

    if (mounted) {
      setState(() => _isLoading = false);
    }
  }

  Future<void> _loadPage(int page) async {
    if (!_hasMore || _isLoadingMore) return;
    setState(() => _isLoadingMore = true);

    try {
      final items = await MediaAccessHelper.loadMediaPage(
        album: _currentAlbum,
        page: page,
        pageSize: _pageSize,
        filter: _activeFilter,
      );

      if (mounted) {
        setState(() {
          _allItems.addAll(items);
          _applyFilter();
          _hasMore = items.length >= _pageSize;
          _currentPage = page;
          _isLoadingMore = false;
        });

        // Auto-select first item (ARS behavior)
        if (_filteredItems.isNotEmpty && _selectedItem == null) {
          _selectedItem = _filteredItems.first;
        }

        // Load thumbnails for newly added items
        _loadThumbnailsBatch(items);
      }
    } catch (e) {
      if (mounted) setState(() => _isLoadingMore = false);
    }
  }

  Future<void> _loadMoreItems() async {
    if (!_isLoadingMore && _hasMore) {
      await _loadPage(_currentPage + 1);
    }
  }

  Future<void> _loadThumbnailsBatch(List<MediaItem> items) async {
    const batchSize = 10;
    for (int i = 0; i < items.length; i += batchSize) {
      final batch = items.skip(i).take(batchSize).toList();
      await Future.wait(batch.map((item) => _loadThumbnail(item)));
      if (mounted) setState(() {});
      await Future.delayed(const Duration(milliseconds: 16));
    }
  }

  Future<void> _loadThumbnail(MediaItem item) async {
    if (item.thumbnail != null) return;
    try {
      final thumb = await MediaAccessHelper.loadThumbnail(item);
      if (thumb != null && mounted) {
        item.thumbnail = thumb;
      }
    } catch (_) {}
  }

  // ── Filter ────────────────────────────────────────────────────────────────

  void _setFilter(MediaFilter filter) {
    if (_activeFilter == filter) return;
    setState(() {
      _activeFilter = filter;
    });
    _loadFirstPage();
  }

  void _applyFilter() {
    switch (_activeFilter) {
      case MediaFilter.all:
        _filteredItems = List.from(_allItems);
        break;
      case MediaFilter.videos:
        _filteredItems = _allItems.where((i) => i.isVideo).toList();
        break;
      case MediaFilter.photos:
        _filteredItems = _allItems.where((i) => !i.isVideo).toList();
        break;
    }
  }

  // ── Selection ─────────────────────────────────────────────────────────────

  void _selectItem(MediaItem item) {
    HapticFeedback.selectionClick();
    setState(() => _selectedItem = item);
  }

  // ── System picker fallback ────────────────────────────────────────────────

  Future<void> _pickFromSystemPicker({
    bool videoOnly = false,
    bool photoOnly = false,
  }) async {
    try {
      final picker = ImagePicker();
      XFile? file;
      if (videoOnly) {
        file = await picker.pickVideo(source: ImageSource.gallery);
      } else if (photoOnly) {
        file = await picker.pickImage(source: ImageSource.gallery);
      } else {
        try {
          file = await picker.pickMedia();
        } catch (_) {
          file = await picker.pickImage(source: ImageSource.gallery);
        }
      }
      if (file != null && mounted) {
        final isVideo = _detectIsVideo(file);
        Navigator.of(context).pop(
          MediaPickerResult(file: file, isVideo: isVideo, aspectRatio: 1.0),
        );
      }
    } catch (_) {}
  }

  bool _detectIsVideo(XFile file) {
    final mimeType = file.mimeType?.toLowerCase() ?? '';
    if (mimeType.startsWith('video/')) return true;
    if (mimeType.startsWith('image/')) return false;
    final path = file.path.toLowerCase();
    return path.endsWith('.mp4') ||
        path.endsWith('.mov') ||
        path.endsWith('.avi') ||
        path.endsWith('.mkv') ||
        path.endsWith('.webm') ||
        path.endsWith('.m4v');
  }

  // ── Confirm selection ─────────────────────────────────────────────────────

  void _confirmSelection() {
    if (_selectedItem == null) return;
    HapticFeedback.mediumImpact();
    final item = _selectedItem!;
    Navigator.of(context).pop(
      MediaPickerResult(
        file: item.xFile,
        isVideo: item.isVideo,
        aspectRatio: item.aspectRatio,
        width: item.width,
        height: item.height,
      ),
    );
  }

  // ── Album dropdown ────────────────────────────────────────────────────────

  void _toggleAlbumDropdown() {
    setState(() => _showAlbumDropdown = !_showAlbumDropdown);
    if (_showAlbumDropdown) {
      _dropdownAnim.forward();
    } else {
      _dropdownAnim.reverse();
    }
  }

  void _selectAlbum(AlbumInfo album) {
    setState(() {
      _currentAlbum = album;
      _showAlbumDropdown = false;
    });
    _dropdownAnim.reverse();
    _loadFirstPage();
  }

  // ── Build ─────────────────────────────────────────────────────────────────

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFF0A0A0A),
      body: Stack(
        children: [
          Column(
            children: [
              _buildTopBar(),
              _buildFilterTabs(),
              Expanded(
                child: _permissionDenied
                    ? _buildPermissionDeniedUI()
                    : _isLoading
                    ? _buildLoadingGrid()
                    : kIsWeb
                    ? _buildWebFallback()
                    : _buildMediaGrid(),
              ),
              _buildBottomBar(),
            ],
          ),
          if (_showAlbumDropdown) _buildAlbumDropdownOverlay(),
        ],
      ),
    );
  }

  Widget _buildTopBar() {
    final albumName = _currentAlbum?.name ?? 'Recents';
    return SafeArea(
      bottom: false,
      child: Container(
        height: 56,
        padding: const EdgeInsets.symmetric(horizontal: 16),
        child: Stack(
          alignment: Alignment.center,
          children: [
            // Close button
            Align(
              alignment: Alignment.centerLeft,
              child: GestureDetector(
                onTap: () => Navigator.of(context).pop(),
                child: Container(
                  width: 36,
                  height: 36,
                  decoration: BoxDecoration(
                    color: Colors.white.withAlpha(20),
                    shape: BoxShape.circle,
                  ),
                  child: const Icon(Icons.close, color: Colors.white, size: 20),
                ),
              ),
            ),
            // Album selector
            GestureDetector(
              onTap: _albums.isNotEmpty ? _toggleAlbumDropdown : null,
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Text(
                    albumName,
                    style: GoogleFonts.manrope(
                      fontSize: 16,
                      fontWeight: FontWeight.w700,
                      color: Colors.white,
                    ),
                  ),
                  if (_albums.isNotEmpty) ...[
                    const SizedBox(width: 4),
                    AnimatedRotation(
                      turns: _showAlbumDropdown ? 0.5 : 0,
                      duration: const Duration(milliseconds: 220),
                      child: const Icon(
                        Icons.keyboard_arrow_down_rounded,
                        color: Colors.white,
                        size: 22,
                      ),
                    ),
                  ],
                ],
              ),
            ),
            // Next button (top right)
            Align(
              alignment: Alignment.centerRight,
              child: GestureDetector(
                onTap: _selectedItem != null ? _confirmSelection : null,
                child: AnimatedContainer(
                  duration: const Duration(milliseconds: 200),
                  padding: const EdgeInsets.symmetric(
                    horizontal: 20,
                    vertical: 8,
                  ),
                  decoration: BoxDecoration(
                    gradient: _selectedItem != null
                        ? AppTheme.primaryGradient
                        : null,
                    color: _selectedItem != null
                        ? null
                        : Colors.white.withAlpha(20),
                    borderRadius: BorderRadius.circular(20),
                  ),
                  child: Text(
                    'Next',
                    style: GoogleFonts.manrope(
                      fontSize: 14,
                      fontWeight: FontWeight.w700,
                      color: _selectedItem != null
                          ? Colors.white
                          : Colors.white38,
                    ),
                  ),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildFilterTabs() {
    return Container(
      height: 40,
      padding: const EdgeInsets.symmetric(horizontal: 16),
      child: Row(
        children: [
          _FilterTab(
            label: 'All',
            isActive: _activeFilter == MediaFilter.all,
            onTap: () => _setFilter(MediaFilter.all),
          ),
          const SizedBox(width: 8),
          _FilterTab(
            label: 'Videos',
            isActive: _activeFilter == MediaFilter.videos,
            onTap: () => _setFilter(MediaFilter.videos),
          ),
          const SizedBox(width: 8),
          _FilterTab(
            label: 'Photos',
            isActive: _activeFilter == MediaFilter.photos,
            onTap: () => _setFilter(MediaFilter.photos),
          ),
        ],
      ),
    );
  }

  Widget _buildLoadingGrid() {
    return GridView.builder(
      padding: const EdgeInsets.only(top: 2),
      gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
        crossAxisCount: 3,
        crossAxisSpacing: 2,
        mainAxisSpacing: 2,
        childAspectRatio: 1,
      ),
      itemCount: 18,
      itemBuilder: (context, index) => Container(
        color: const Color(0xFF1A1A1A),
        child: const _ShimmerCell(),
      ),
    );
  }

  Widget _buildWebFallback() {
    return Center(
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 40),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              width: 88,
              height: 88,
              decoration: BoxDecoration(
                color: AppTheme.primary.withAlpha(30),
                shape: BoxShape.circle,
              ),
              child: const Icon(
                Icons.photo_library_rounded,
                color: AppTheme.primary,
                size: 44,
              ),
            ),
            const SizedBox(height: 20),
            Text(
              'Select from Device',
              style: GoogleFonts.manrope(
                fontSize: 18,
                fontWeight: FontWeight.w700,
                color: Colors.white,
              ),
            ),
            const SizedBox(height: 10),
            Text(
              'Browse your photos and videos',
              style: GoogleFonts.manrope(fontSize: 13, color: Colors.white60),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 28),
            GestureDetector(
              onTap: () => _pickFromSystemPicker(),
              child: Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 32,
                  vertical: 14,
                ),
                decoration: BoxDecoration(
                  gradient: AppTheme.primaryGradient,
                  borderRadius: BorderRadius.circular(28),
                ),
                child: Text(
                  'Browse Gallery',
                  style: GoogleFonts.manrope(
                    fontSize: 15,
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

  Widget _buildMediaGrid() {
    if (_filteredItems.isEmpty && !_isLoadingMore) {
      return Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(
              _activeFilter == MediaFilter.videos
                  ? Icons.videocam_off_rounded
                  : Icons.photo_library_outlined,
              color: Colors.white38,
              size: 56,
            ),
            const SizedBox(height: 16),
            Text(
              _activeFilter == MediaFilter.videos
                  ? 'No videos found'
                  : _activeFilter == MediaFilter.photos
                  ? 'No photos found'
                  : 'No media found',
              style: GoogleFonts.manrope(fontSize: 15, color: Colors.white54),
            ),
          ],
        ),
      );
    }

    return GridView.builder(
      controller: _scrollController,
      padding: const EdgeInsets.only(top: 2, bottom: 2),
      gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
        crossAxisCount: 3,
        crossAxisSpacing: 2,
        mainAxisSpacing: 2,
        childAspectRatio: 1,
      ),
      itemCount: _filteredItems.length + (_isLoadingMore ? 3 : 0),
      itemBuilder: (context, index) {
        if (index >= _filteredItems.length) {
          return Container(
            color: const Color(0xFF1A1A1A),
            child: const _ShimmerCell(),
          );
        }

        final item = _filteredItems[index];
        final isSelected = _selectedItem?.id == item.id;

        return GestureDetector(
          onTap: () => _selectItem(item),
          child: _ARSMediaCell(item: item, isSelected: isSelected),
        );
      },
    );
  }

  Widget _buildAlbumDropdownOverlay() {
    return Positioned(
      top: 0,
      left: 0,
      right: 0,
      bottom: 0,
      child: GestureDetector(
        onTap: () {
          setState(() => _showAlbumDropdown = false);
          _dropdownAnim.reverse();
        },
        behavior: HitTestBehavior.opaque,
        child: Stack(
          children: [
            Container(color: Colors.black.withAlpha(100)),
            Positioned(
              top: 96,
              left: 20,
              right: 20,
              child: GestureDetector(
                onTap: () {}, // absorb taps
                child: AnimatedBuilder(
                  animation: _dropdownAnim,
                  builder: (context, child) {
                    return FadeTransition(
                      opacity: _dropdownAnim,
                      child: SlideTransition(
                        position:
                            Tween<Offset>(
                              begin: const Offset(0, -0.1),
                              end: Offset.zero,
                            ).animate(
                              CurvedAnimation(
                                parent: _dropdownAnim,
                                curve: Curves.easeOutCubic,
                              ),
                            ),
                        child: child,
                      ),
                    );
                  },
                  child: Container(
                    constraints: const BoxConstraints(maxHeight: 320),
                    decoration: BoxDecoration(
                      color: const Color(0xFF1E1E1E),
                      borderRadius: BorderRadius.circular(16),
                      boxShadow: [
                        BoxShadow(
                          color: Colors.black.withAlpha(120),
                          blurRadius: 24,
                          offset: const Offset(0, 8),
                        ),
                      ],
                    ),
                    child: ListView(
                      shrinkWrap: true,
                      children: _albums.map((album) {
                        final isSelected = album.id == _currentAlbum?.id;
                        return GestureDetector(
                          onTap: () => _selectAlbum(album),
                          child: Container(
                            padding: const EdgeInsets.symmetric(
                              horizontal: 20,
                              vertical: 14,
                            ),
                            decoration: BoxDecoration(
                              color: isSelected
                                  ? AppTheme.primary.withAlpha(20)
                                  : Colors.transparent,
                              borderRadius: BorderRadius.circular(16),
                            ),
                            child: Row(
                              children: [
                                Expanded(
                                  child: Column(
                                    crossAxisAlignment:
                                        CrossAxisAlignment.start,
                                    children: [
                                      Text(
                                        album.name,
                                        style: GoogleFonts.manrope(
                                          fontSize: 14,
                                          fontWeight: isSelected
                                              ? FontWeight.w700
                                              : FontWeight.w500,
                                          color: isSelected
                                              ? AppTheme.primary
                                              : Colors.white,
                                        ),
                                      ),
                                      Text(
                                        '${album.count} items',
                                        style: GoogleFonts.manrope(
                                          fontSize: 11,
                                          color: Colors.white38,
                                        ),
                                      ),
                                    ],
                                  ),
                                ),
                                if (isSelected)
                                  const Icon(
                                    Icons.check_rounded,
                                    color: AppTheme.primary,
                                    size: 18,
                                  ),
                              ],
                            ),
                          ),
                        );
                      }).toList(),
                    ),
                  ),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildPermissionDeniedUI() {
    return Center(
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 40),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              width: 88,
              height: 88,
              decoration: BoxDecoration(
                color: AppTheme.primary.withAlpha(30),
                shape: BoxShape.circle,
              ),
              child: const Icon(
                Icons.photo_library_rounded,
                color: AppTheme.primary,
                size: 44,
              ),
            ),
            const SizedBox(height: 20),
            Text(
              'Allow Gallery Access',
              style: GoogleFonts.manrope(
                fontSize: 18,
                fontWeight: FontWeight.w700,
                color: Colors.white,
              ),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 10),
            Text(
              'ArsNepal needs access to your photos and videos to let you share your moments.',
              style: GoogleFonts.manrope(
                fontSize: 13,
                color: Colors.white60,
                height: 1.5,
              ),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 28),
            GestureDetector(
              onTap: () async {
                final granted = await MediaAccessHelper.requestPermission();
                if (granted && mounted) {
                  setState(() {
                    _permissionDenied = false;
                    _permissionGranted = true;
                  });
                  await _loadAlbums();
                }
              },
              child: Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 32,
                  vertical: 14,
                ),
                decoration: BoxDecoration(
                  gradient: AppTheme.primaryGradient,
                  borderRadius: BorderRadius.circular(28),
                ),
                child: Text(
                  'Allow Access',
                  style: GoogleFonts.manrope(
                    fontSize: 15,
                    fontWeight: FontWeight.w700,
                    color: Colors.white,
                  ),
                ),
              ),
            ),
            const SizedBox(height: 16),
            GestureDetector(
              onTap: () => _pickFromSystemPicker(),
              child: Text(
                'Pick from System Gallery',
                style: GoogleFonts.manrope(
                  fontSize: 14,
                  fontWeight: FontWeight.w600,
                  color: AppTheme.primary,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildBottomBar() {
    final hasSelection = _selectedItem != null;
    return SafeArea(
      top: false,
      child: Container(
        padding: const EdgeInsets.fromLTRB(16, 12, 16, 12),
        decoration: BoxDecoration(
          color: const Color(0xFF0A0A0A),
          border: Border(
            top: BorderSide(color: Colors.white.withAlpha(20), width: 0.5),
          ),
        ),
        child: Row(
          children: [
            Expanded(
              child: Text(
                hasSelection
                    ? (_selectedItem!.isVideo
                          ? 'Video selected'
                          : 'Photo selected')
                    : 'Tap to select',
                style: GoogleFonts.manrope(fontSize: 13, color: Colors.white54),
              ),
            ),
            GestureDetector(
              onTap: hasSelection ? _confirmSelection : null,
              child: AnimatedContainer(
                duration: const Duration(milliseconds: 200),
                padding: const EdgeInsets.symmetric(
                  horizontal: 32,
                  vertical: 12,
                ),
                decoration: BoxDecoration(
                  gradient: hasSelection ? AppTheme.primaryGradient : null,
                  color: hasSelection ? null : Colors.white.withAlpha(20),
                  borderRadius: BorderRadius.circular(24),
                ),
                child: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Text(
                      'Next',
                      style: GoogleFonts.manrope(
                        fontSize: 15,
                        fontWeight: FontWeight.w700,
                        color: hasSelection ? Colors.white : Colors.white38,
                      ),
                    ),
                    if (hasSelection) ...[
                      const SizedBox(width: 6),
                      const Icon(
                        Icons.arrow_forward_rounded,
                        color: Colors.white,
                        size: 18,
                      ),
                    ],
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

// ─── ARS Media Cell ───────────────────────────────────────────────────────────

class _ARSMediaCell extends StatelessWidget {
  final MediaItem item;
  final bool isSelected;

  const _ARSMediaCell({required this.item, required this.isSelected});

  @override
  Widget build(BuildContext context) {
    return Stack(
      fit: StackFit.expand,
      children: [
        // Thumbnail — square crop
        item.thumbnail != null
            ? Image.memory(
                item.thumbnail!,
                fit: BoxFit.cover,
                gaplessPlayback: true,
                errorBuilder: (_, __, ___) => Container(
                  color: const Color(0xFF1A1A1A),
                  child: const Icon(
                    Icons.image,
                    color: Colors.white24,
                    size: 28,
                  ),
                ),
              )
            : Container(
                color: const Color(0xFF1A1A1A),
                child: const Center(child: _ShimmerCell()),
              ),

        // White border highlight when selected
        if (isSelected)
          Container(
            decoration: BoxDecoration(
              border: Border.all(color: Colors.white, width: 3),
            ),
          ),

        // Dim overlay when not selected (subtle)
        if (!isSelected) Container(color: Colors.black.withAlpha(20)),

        // Video duration badge
        if (item.isVideo && item.duration != null)
          Positioned(
            bottom: 4,
            right: 4,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 5, vertical: 2),
              decoration: BoxDecoration(
                color: Colors.black.withAlpha(160),
                borderRadius: BorderRadius.circular(4),
              ),
              child: Row(
                mainAxisSize: MainAxisSize.min,
                children: [
                  const Icon(Icons.videocam, color: Colors.white, size: 10),
                  const SizedBox(width: 2),
                  Text(
                    _formatDuration(item.duration!),
                    style: GoogleFonts.manrope(
                      fontSize: 10,
                      fontWeight: FontWeight.w600,
                      color: Colors.white,
                    ),
                  ),
                ],
              ),
            ),
          ),

        // Checkmark badge when selected (ARS style)
        if (isSelected)
          Positioned(
            top: 6,
            right: 6,
            child: Container(
              width: 22,
              height: 22,
              decoration: BoxDecoration(
                color: AppTheme.primary,
                shape: BoxShape.circle,
                border: Border.all(color: Colors.white, width: 2),
              ),
              child: const Icon(
                Icons.check_rounded,
                color: Colors.white,
                size: 12,
              ),
            ),
          ),
      ],
    );
  }

  String _formatDuration(Duration d) {
    final m = d.inMinutes.remainder(60).toString().padLeft(2, '0');
    final s = d.inSeconds.remainder(60).toString().padLeft(2, '0');
    return '$m:$s';
  }
}

// ─── Shimmer Cell ─────────────────────────────────────────────────────────────

class _ShimmerCell extends StatefulWidget {
  const _ShimmerCell();

  @override
  State<_ShimmerCell> createState() => _ShimmerCellState();
}

class _ShimmerCellState extends State<_ShimmerCell>
    with SingleTickerProviderStateMixin {
  late AnimationController _ctrl;

  @override
  void initState() {
    super.initState();
    _ctrl = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1200),
    )..repeat();
  }

  @override
  void dispose() {
    _ctrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: _ctrl,
      builder: (context, child) {
        return Container(
          decoration: BoxDecoration(
            gradient: LinearGradient(
              begin: Alignment.centerLeft,
              end: Alignment.centerRight,
              colors: const [
                Color(0xFF1A1A1A),
                Color(0xFF2A2A2A),
                Color(0xFF1A1A1A),
              ],
              stops: [
                (_ctrl.value - 0.3).clamp(0.0, 1.0),
                _ctrl.value.clamp(0.0, 1.0),
                (_ctrl.value + 0.3).clamp(0.0, 1.0),
              ],
            ),
          ),
        );
      },
    );
  }
}

// ─── Filter Tab ───────────────────────────────────────────────────────────────

class _FilterTab extends StatelessWidget {
  final String label;
  final bool isActive;
  final VoidCallback onTap;

  const _FilterTab({
    required this.label,
    required this.isActive,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 200),
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
        decoration: BoxDecoration(
          color: isActive ? Colors.white : Colors.white.withAlpha(20),
          borderRadius: BorderRadius.circular(20),
        ),
        child: Text(
          label,
          style: GoogleFonts.manrope(
            fontSize: 13,
            fontWeight: isActive ? FontWeight.w700 : FontWeight.w500,
            color: isActive ? Colors.black : Colors.white70,
          ),
        ),
      ),
    );
  }
}
