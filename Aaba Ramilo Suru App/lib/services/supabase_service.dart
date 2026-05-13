/// ArsBackendService is intentionally a stub.
/// All backend communication goes through ApiService (Dio → backend API).
/// This file is kept as a stub to avoid breaking any lingering imports.
class ArsBackendService {
  static ArsBackendService? _instance;
  static ArsBackendService get instance => _instance ??= ArsBackendService._();
  ArsBackendService._();

  /// No-op initializer — all calls go through the backend API.
  static Future<void> initialize() async {}
}

// Alias for backward compatibility with any lingering references
typedef SupabaseService = ArsBackendService;
