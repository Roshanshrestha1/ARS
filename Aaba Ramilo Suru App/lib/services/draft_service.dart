import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';

class DraftModel {
  final String id;
  final String description;
  final String filePath;
  final bool isVideo;
  final DateTime savedAt;
  final String? thumbnailPath;

  DraftModel({
    required this.id,
    required this.description,
    required this.filePath,
    required this.isVideo,
    required this.savedAt,
    this.thumbnailPath,
  });

  Map<String, dynamic> toJson() => {
    'id': id,
    'description': description,
    'filePath': filePath,
    'isVideo': isVideo,
    'savedAt': savedAt.toIso8601String(),
    'thumbnailPath': thumbnailPath,
  };

  factory DraftModel.fromJson(Map<String, dynamic> json) => DraftModel(
    id: json['id'] as String,
    description: json['description'] as String,
    filePath: json['filePath'] as String,
    isVideo: json['isVideo'] as bool,
    savedAt: DateTime.parse(json['savedAt'] as String),
    thumbnailPath: json['thumbnailPath'] as String?,
  );
}

class DraftService {
  static const String _key = 'arsnepal_drafts';

  /// Notifier incremented whenever drafts are added or deleted.
  /// Widgets can listen to this to refresh their draft count.
  static final ValueNotifier<int> draftsChangedNotifier = ValueNotifier(0);

  static Future<List<DraftModel>> loadDrafts() async {
    final prefs = await SharedPreferences.getInstance();
    final raw = prefs.getString(_key);
    if (raw == null) return [];
    try {
      final list = jsonDecode(raw) as List<dynamic>;
      return list
          .map((e) => DraftModel.fromJson(e as Map<String, dynamic>))
          .toList()
        ..sort((a, b) => b.savedAt.compareTo(a.savedAt));
    } catch (_) {
      return [];
    }
  }

  static Future<void> saveDraft(DraftModel draft) async {
    final prefs = await SharedPreferences.getInstance();
    final drafts = await loadDrafts();
    drafts.insert(0, draft);
    await prefs.setString(
      _key,
      jsonEncode(drafts.map((d) => d.toJson()).toList()),
    );
    draftsChangedNotifier.value++;
  }

  static Future<void> deleteDraft(String id) async {
    final prefs = await SharedPreferences.getInstance();
    final drafts = await loadDrafts();
    drafts.removeWhere((d) => d.id == id);
    await prefs.setString(
      _key,
      jsonEncode(drafts.map((d) => d.toJson()).toList()),
    );
    draftsChangedNotifier.value++;
  }
}
