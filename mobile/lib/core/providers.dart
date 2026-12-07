
import 'package:flutter_riverpod/flutter_riverpod.dart';

// Temporary settings model
class AppSettings {
  final bool simpleMode;

  const AppSettings({
    this.simpleMode = false,
  });
}

// Temporary provider until actual settings storage is implemented
final switchedProvider = Provider<AsyncValue<AppSettings>>((ref) {
  return const AsyncData(AppSettings(simpleMode: false));
});

// Temporary locale provider
final localeProvider = Provider<String?>((ref) {
  return null; // Uses system locale
});
