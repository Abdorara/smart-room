import 'dart:async';
import 'dart:convert';

import 'package:http/http.dart' as http;

import 'config.dart';

/// Bilingual line (Arabic first, French under it) for the door screen.
class Msg {
  final String ar, fr;
  const Msg(this.ar, this.fr);
}

/// Result of a door request. [status] is the HTTP status, 0 when the network failed.
class DoorReply {
  final int status;
  final Map<String, dynamic> body;
  const DoorReply(this.status, this.body);
  bool get ok => status == 200 && body['error'] == null;
  String? get error => status == 0 ? 'net' : body['error'] as String?;
}

class DoorApi {
  final http.Client _c;
  DoorApi([http.Client? c]) : _c = c ?? http.Client();

  Future<DoorReply> _post(Map<String, dynamic> body) async {
    try {
      final r = await _c
          .post(Uri.parse('$supaUrl/functions/v1/door'),
              headers: {'Content-Type': 'application/json', 'apikey': anonKey, 'Authorization': 'Bearer $anonKey'},
              body: jsonEncode(body))
          .timeout(const Duration(seconds: 12));
      Map<String, dynamic> j = {};
      try {
        final d = jsonDecode(utf8.decode(r.bodyBytes));
        if (d is Map) j = Map<String, dynamic>.from(d);
      } catch (_) {}
      return DoorReply(r.statusCode, j);
    } on TimeoutException {
      return const DoorReply(0, {});
    } catch (_) {
      return const DoorReply(0, {});
    }
  }

  Future<DoorReply> pair(String code) => _post({'action': 'pair', 'code': code.trim().toUpperCase()});
  Future<DoorReply> info(String door, String token) => _post({'action': 'info', 'door': door, 'token': token});
  Future<DoorReply> checkin(String door, String token, String nonce, String uid, String mac) =>
      _post({'action': 'checkin', 'door': door, 'token': token, 'nonce': nonce, 'uid': uid, 'mac': mac});
}

/// Why a tap was refused (server reasons and local reader errors).
Msg reasonMsg(String? reason, {List<String> rooms = const []}) {
  final r = rooms.join(' / ');
  switch (reason) {
    case 'time':
      return const Msg('خارج وقت حصتك في هذه القاعة', 'Hors de l’horaire de votre séance');
    case 'room':
      return Msg('حصتك الآن في قاعة أخرى${r.isEmpty ? '' : ': $r'}', 'Votre séance est dans une autre salle${r.isEmpty ? '' : ' : $r'}');
    case 'nosession':
      return const Msg('لا حصة لك في هذه القاعة الآن', 'Pas de séance pour vous ici maintenant');
    case 'unknown':
    case 'notenrolled':
      return const Msg('الحضور غير مفعّل في هذا الهاتف', 'Présence non activée sur ce téléphone');
    case 'sig':
      return const Msg('تعذّر التحقق من الهاتف. فعّله من جديد من حسابك', 'Vérification impossible : réactivez depuis votre compte');
    case 'inactive':
      return const Msg('الحساب غير نشط', 'Compte inactif');
    case 'replay':
      return const Msg('مسح مكرّر، أعد المحاولة', 'Passage répété, réessayez');
    case 'noapp':
      return const Msg('افتح قفل الهاتف (تطبيق SmartRoom مطلوب)', 'Déverrouillez le téléphone (application SmartRoom requise)');
    case 'notphone':
      return const Msg('بطاقة غير مدعومة', 'Carte non prise en charge');
    case 'net':
      return const Msg('لا اتصال بالإنترنت', 'Pas de connexion Internet');
    case 'door':
      return const Msg('هذا الجهاز لم يعد مربوطاً بقاعة', 'Ce lecteur n’est plus appairé');
    case 'server':
      return const Msg('خطأ في الخادم، أعد المحاولة', 'Erreur serveur, réessayez');
    default:
      return const Msg('أبقِ الهاتف قريباً وأعد المحاولة', 'Gardez le téléphone proche et réessayez');
  }
}

const kindAr = {'lec': 'محاضرة', 'td': 'أعمال موجهة', 'tp': 'أعمال تطبيقية', 'ead': 'عن بعد'};
const kindFr = {'lec': 'Cours', 'td': 'TD', 'tp': 'TP', 'ead': 'À distance'};

/// "ANUM1 · أعمال موجهة · 08:00–09:30"
String sessionLine(Map<String, dynamic>? s, {bool fr = false}) {
  if (s == null) return '';
  final k = (fr ? kindFr : kindAr)[s['kind']] ?? s['kind'] ?? '';
  final t = s['start'] != null ? '${s['start']}–${s['end']}' : '';
  return [s['code'], k, t].where((x) => x != null && '$x'.isNotEmpty).join(' · ');
}

/// Current or next session of today for the door screen, given minutes since midnight.
Map<String, dynamic>? currentOrNext(List<dynamic> today, int nowMin) {
  int m(String hhmm) => int.parse(hhmm.substring(0, 2)) * 60 + int.parse(hhmm.substring(3, 5));
  for (final x in today) {
    final s = Map<String, dynamic>.from(x as Map);
    if (s['end'] != null && m(s['end'] as String) > nowMin) return s;
  }
  return null;
}
