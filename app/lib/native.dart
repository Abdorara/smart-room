import 'package:flutter/services.dart';

/// Bridge to the Kotlin side (MainActivity + SrHceService).
class Native {
  static const _m = MethodChannel('smartroom/native');
  static const _taps = EventChannel('smartroom/taps');

  static Future<String?> getPref(String k) => _m.invokeMethod<String>('getPref', {'k': k});
  static Future<void> setPref(String k, String? v) => _m.invokeMethod<void>('setPref', {'k': k, 'v': v});

  /// {nfc, enabled, hce, enrolled, tname, ver}
  static Future<Map<String, dynamic>> state() async =>
      Map<String, dynamic>.from(await _m.invokeMethod<Map<dynamic, dynamic>>('state') ?? const {});
  static Future<Map<String, dynamic>> enroll(String uid, String key, String tname, String name) async =>
      Map<String, dynamic>.from(await _m.invokeMethod<Map<dynamic, dynamic>>('enroll', {'uid': uid, 'key': key, 'tname': tname, 'name': name}) ?? const {});
  static Future<Map<String, dynamic>> unenroll() async =>
      Map<String, dynamic>.from(await _m.invokeMethod<Map<dynamic, dynamic>>('unenroll') ?? const {});

  static Future<void> keepOn(bool on) => _m.invokeMethod<void>('keepOn', {'on': on});
  static Future<void> startReader(String room) => _m.invokeMethod<void>('startReader', {'room': room});
  static Future<void> stopReader() => _m.invokeMethod<void>('stopReader');
  static Future<void> nfcSettings() => _m.invokeMethod<void>('nfcSettings');

  /// Door phone: one event per tap. {ok:true, nonce, uid, mac} or {ok:false, err}
  static Stream<Map<String, dynamic>> taps() =>
      _taps.receiveBroadcastStream().map((e) => Map<String, dynamic>.from(e as Map));
}
