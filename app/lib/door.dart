import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import 'api.dart';
import 'native.dart';

const _bg = Color(0xFF0C171B), _card = Color(0xFF13232A), _ink = Color(0xFFE5EEF1), _mut = Color(0xFF9CB0B8);
const _ok = Color(0xFF0E7A4E), _bad = Color(0xFFC3262E), _cyan = Color(0xFF12B1D1), _brand = Color(0xFF2241AB);

/// Pair this phone with a room using the one-time code created in the admin page.
class DoorSetup extends StatefulWidget {
  final void Function(String door, String token, String room, bool demo) onPaired;
  const DoorSetup({super.key, required this.onPaired});
  @override
  State<DoorSetup> createState() => _DoorSetupState();
}

class _DoorSetupState extends State<DoorSetup> {
  final _code = TextEditingController();
  final _api = DoorApi();
  bool _busy = false;
  String? _err;

  Future<void> _pair() async {
    final code = _code.text.trim();
    if (code.length < 6) {
      setState(() => _err = 'أدخل الرمز كاملاً · Saisissez le code complet');
      return;
    }
    setState(() { _busy = true; _err = null; });
    final r = await _api.pair(code);
    if (!mounted) return;
    if (!r.ok) {
      setState(() {
        _busy = false;
        _err = r.error == 'code' ? 'رمز غير صحيح أو منتهي الصلاحية · Code invalide ou expiré' : '${reasonMsg(r.error).ar} · ${reasonMsg(r.error).fr}';
      });
      return;
    }
    final b = r.body, door = '${b['door']}', token = '${b['token']}', room = '${b['room']}', demo = b['demo'] == true;
    await Native.setPref('door', door);
    await Native.setPref('token', token);
    await Native.setPref('room', room);
    await Native.setPref('demo', demo ? '1' : '0');
    widget.onPaired(door, token, room, demo);
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        backgroundColor: _bg,
        appBar: AppBar(backgroundColor: _card, foregroundColor: _ink, title: const Text('جهاز باب القاعة · Lecteur de porte')),
        body: ListView(padding: const EdgeInsets.all(24), children: [
          const Text('أدخل رمز الربط الذي أنشأته الإدارة لهذه القاعة (صفحة الإدارة ← القاعات ← أجهزة الأبواب).',
              style: TextStyle(color: _ink, fontSize: 17, height: 1.5)),
          const SizedBox(height: 6),
          const Text('Saisissez le code d’appairage créé par l’administration pour cette salle.', style: TextStyle(color: _mut, fontSize: 14)),
          const SizedBox(height: 22),
          TextField(
            controller: _code,
            textCapitalization: TextCapitalization.characters,
            textDirection: TextDirection.ltr,
            textAlign: TextAlign.center,
            maxLength: 12,
            style: const TextStyle(color: _ink, fontSize: 30, letterSpacing: 6, fontWeight: FontWeight.w700),
            decoration: InputDecoration(
              filled: true, fillColor: _card, counterText: '', hintText: 'ABCD2345',
              hintStyle: const TextStyle(color: _mut, letterSpacing: 6),
              border: OutlineInputBorder(borderRadius: BorderRadius.circular(14)),
            ),
            onSubmitted: (_) => _pair(),
          ),
          if (_err != null) Padding(padding: const EdgeInsets.only(top: 12), child: Text(_err!, style: const TextStyle(color: Color(0xFFFF8D91), fontSize: 15))),
          const SizedBox(height: 20),
          FilledButton(
            style: FilledButton.styleFrom(backgroundColor: _brand, minimumSize: const Size.fromHeight(54)),
            onPressed: _busy ? null : _pair,
            child: Text(_busy ? '…' : 'ربط · Appairer', style: const TextStyle(fontSize: 18)),
          ),
        ]),
      );
}

/// Full-screen door reader: room, current/next session, and the result of each tap.
class DoorScreen extends StatefulWidget {
  final String door, token, room;
  final bool demo;
  final VoidCallback onUnpaired;
  const DoorScreen({super.key, required this.door, required this.token, required this.room, required this.demo, required this.onUnpaired});
  @override
  State<DoorScreen> createState() => _DoorScreenState();
}

class _DoorScreenState extends State<DoorScreen> with WidgetsBindingObserver {
  final _api = DoorApi();
  StreamSubscription<Map<String, dynamic>>? _sub;
  Timer? _tick, _refresh, _clear;
  Map<String, dynamic>? _info;
  Map<String, dynamic> _nfc = const {};
  Map<String, dynamic>? _result;
  bool _busy = false, _gone = false;
  DateTime _now = DateTime.now();

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    Native.keepOn(true);
    Native.startReader(widget.room);
    _sub = Native.taps().listen(_onTap);
    _tick = Timer.periodic(const Duration(seconds: 20), (_) => setState(() => _now = DateTime.now()));
    _refresh = Timer.periodic(const Duration(seconds: 60), (_) => _load());
    _load();
    _checkNfc();
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _sub?.cancel();
    _tick?.cancel();
    _refresh?.cancel();
    _clear?.cancel();
    Native.stopReader();
    Native.keepOn(false);
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState s) {
    if (s == AppLifecycleState.resumed) { _checkNfc(); _load(); }
  }

  Future<void> _checkNfc() async {
    final s = await Native.state();
    if (mounted) setState(() => _nfc = s);
  }

  Future<void> _load() async {
    final r = await _api.info(widget.door, widget.token);
    if (!mounted) return;
    setState(() {
      if (r.status == 403) _gone = true;
      if (r.ok) _info = r.body;
    });
  }

  void _show(bool ok, String title, String line, String sub) {
    HapticFeedback.heavyImpact();
    SystemSound.play(SystemSoundType.click);
    _clear?.cancel();
    setState(() => _result = {'ok': ok, 'title': title, 'line': line, 'sub': sub});
    _clear = Timer(Duration(seconds: ok ? 5 : 6), () { if (mounted) setState(() => _result = null); });
  }

  Future<void> _onTap(Map<String, dynamic> e) async {
    if (_busy || _gone) return;
    if (e['ok'] != true) {
      final m = reasonMsg(e['err'] as String?);
      _show(false, m.ar, '', m.fr);
      return;
    }
    setState(() => _busy = true);
    final r = await _api.checkin(widget.door, widget.token, '${e['nonce']}', '${e['uid']}', '${e['mac']}');
    if (!mounted) return;
    setState(() => _busy = false);
    if (r.status == 403) {
      setState(() => _gone = true);
      final m = reasonMsg('door');
      _show(false, m.ar, '', m.fr);
      return;
    }
    if (!r.ok) {
      final m = reasonMsg(r.error ?? 'server');
      _show(false, m.ar, '', m.fr);
      return;
    }
    final j = r.body, who = '${j['name'] ?? j['teacher'] ?? ''}';
    final ses = j['ses'] is Map ? Map<String, dynamic>.from(j['ses'] as Map) : null;
    if (j['ok'] == true) {
      _show(true, who, sessionLine(ses), widget.demo || j['demo'] == true ? 'وضع تجربة · Mode démo' : 'تم تسجيل حضورك · Présence enregistrée');
      _load();
    } else {
      final m = reasonMsg(j['reason'] as String?, rooms: ses == null ? const [] : List<String>.from(ses['rooms'] as List? ?? const []));
      _show(false, who.isEmpty ? m.ar : who, m.ar, m.fr);
    }
  }

  Future<void> _askUnpair() async {
    final yes = await showDialog<bool>(
      context: context,
      builder: (c) => AlertDialog(
        title: const Text('إلغاء ربط هذا الجهاز؟'),
        content: Text('لن يعمل هذا الهاتف كجهاز باب للقاعة ${widget.room} حتى يُربط برمز جديد.'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(c, false), child: const Text('رجوع')),
          FilledButton(style: FilledButton.styleFrom(backgroundColor: _bad), onPressed: () => Navigator.pop(c, true), child: const Text('إلغاء الربط')),
        ],
      ),
    );
    if (yes != true) return;
    for (final k in ['door', 'token', 'room', 'demo']) { await Native.setPref(k, null); }
    await Native.stopReader();
    widget.onUnpaired();
  }

  String _clock() => '${_now.hour.toString().padLeft(2, '0')}:${_now.minute.toString().padLeft(2, '0')}';

  @override
  Widget build(BuildContext context) {
    final today = (_info?['today'] as List?) ?? const [];
    final cur = currentOrNext(today, _now.hour * 60 + _now.minute);
    final demo = widget.demo || _info?['demo'] == true;
    final nfcOff = _nfc.isNotEmpty && (_nfc['nfc'] != true || _nfc['enabled'] != true);
    return PopScope(
      canPop: false,
      child: Scaffold(
        backgroundColor: _bg,
        body: SafeArea(
          child: Stack(children: [
            Padding(
              padding: const EdgeInsets.all(22),
              child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                Row(children: [
                  Expanded(
                    child: GestureDetector(
                      onLongPress: _askUnpair,
                      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                        const Text('القاعة · Salle', style: TextStyle(color: _mut, fontSize: 16)),
                        Text(widget.room, style: const TextStyle(color: _ink, fontSize: 64, fontWeight: FontWeight.w800, height: 1.1)),
                      ]),
                    ),
                  ),
                  Column(crossAxisAlignment: CrossAxisAlignment.end, children: [
                    Text(_clock(), style: const TextStyle(color: _ink, fontSize: 30, fontWeight: FontWeight.w700)),
                    if (demo)
                      Container(
                        margin: const EdgeInsets.only(top: 6),
                        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                        decoration: BoxDecoration(color: const Color(0xFF9A5600), borderRadius: BorderRadius.circular(20)),
                        child: const Text('تجربة · Démo', style: TextStyle(color: Colors.white, fontSize: 13)),
                      ),
                  ]),
                ]),
                const SizedBox(height: 18),
                Container(
                  padding: const EdgeInsets.all(16),
                  decoration: BoxDecoration(color: _card, borderRadius: BorderRadius.circular(16)),
                  child: cur == null
                      ? const Text('لا حصص أخرى اليوم في هذه القاعة · Plus de séance aujourd’hui', style: TextStyle(color: _mut, fontSize: 16))
                      : Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                          Text(sessionLine(cur), style: const TextStyle(color: _ink, fontSize: 20, fontWeight: FontWeight.w700)),
                          const SizedBox(height: 4),
                          Text([(cur['teachers'] as List?)?.join(' + '), (cur['cls'] as List?)?.join(' + ')].where((x) => x != null && x.isNotEmpty).join(' · '),
                              style: const TextStyle(color: _mut, fontSize: 15)),
                        ]),
                ),
                const Spacer(),
                if (_gone)
                  _banner('هذا الجهاز لم يعد مربوطاً. اضغط مطولاً على اسم القاعة لإلغاء الربط ثم اربطه برمز جديد.', null)
                else if (nfcOff)
                  _banner('NFC مطفأ في هذا الهاتف · NFC désactivé', () => Native.nfcSettings())
                else ...[
                  const Icon(Icons.nfc, color: _cyan, size: 120),
                  const SizedBox(height: 12),
                  Text(_busy ? 'جارٍ التحقق… · Vérification…' : 'قرّب هاتفك هنا', textAlign: TextAlign.center,
                      style: const TextStyle(color: _ink, fontSize: 30, fontWeight: FontWeight.w700)),
                  const Text('Approchez votre téléphone (déverrouillé)', textAlign: TextAlign.center, style: TextStyle(color: _mut, fontSize: 16)),
                ],
                const Spacer(),
              ]),
            ),
            if (_result != null)
              Positioned.fill(
                child: GestureDetector(
                  onTap: () => setState(() => _result = null),
                  child: ResultCard(ok: _result!['ok'] == true, title: '${_result!['title']}', room: widget.room, line: '${_result!['line']}', sub: '${_result!['sub']}'),
                ),
              ),
          ]),
        ),
      ),
    );
  }

  Widget _banner(String text, VoidCallback? onTap) => Column(children: [
        Text(text, textAlign: TextAlign.center, style: const TextStyle(color: Color(0xFFFFC070), fontSize: 20)),
        if (onTap != null) Padding(padding: const EdgeInsets.only(top: 12), child: FilledButton(onPressed: onTap, child: const Text('فتح الإعدادات · Réglages'))),
      ]);
}

/// Green (accepted) or red (refused) full-screen card: teacher name, room, session.
class ResultCard extends StatelessWidget {
  final bool ok;
  final String title, room, line, sub;
  const ResultCard({super.key, required this.ok, required this.title, required this.room, required this.line, required this.sub});

  @override
  Widget build(BuildContext context) => Container(
        color: ok ? _ok : _bad,
        padding: const EdgeInsets.all(28),
        alignment: Alignment.center,
        child: Column(mainAxisSize: MainAxisSize.min, children: [
          Icon(ok ? Icons.check_circle : Icons.cancel, color: Colors.white, size: 110),
          const SizedBox(height: 14),
          Text(title, textAlign: TextAlign.center, style: const TextStyle(color: Colors.white, fontSize: 38, fontWeight: FontWeight.w800, height: 1.2)),
          const SizedBox(height: 10),
          Text('القاعة $room · Salle $room', textAlign: TextAlign.center, style: const TextStyle(color: Colors.white, fontSize: 26, fontWeight: FontWeight.w700)),
          if (line.isNotEmpty) Padding(padding: const EdgeInsets.only(top: 10), child: Text(line, textAlign: TextAlign.center, style: const TextStyle(color: Colors.white, fontSize: 20))),
          if (sub.isNotEmpty) Padding(padding: const EdgeInsets.only(top: 12), child: Text(sub, textAlign: TextAlign.center, style: const TextStyle(color: Color(0xE6FFFFFF), fontSize: 17))),
        ]),
      );
}
