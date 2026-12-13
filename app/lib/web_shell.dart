import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:webview_flutter/webview_flutter.dart';

import 'config.dart';
import 'native.dart';

/// The SmartRoom platform itself (all roles), with a small bridge for the teacher's NFC check-in.
class WebShell extends StatefulWidget {
  final VoidCallback onDoorMode;
  const WebShell({super.key, required this.onDoorMode});
  @override
  State<WebShell> createState() => _WebShellState();
}

class _WebShellState extends State<WebShell> {
  late final WebViewController _c;
  bool _loading = true, _failed = false;

  @override
  void initState() {
    super.initState();
    _c = WebViewController()
      ..setJavaScriptMode(JavaScriptMode.unrestricted)
      ..setBackgroundColor(const Color(0xFF0C171B))
      ..addJavaScriptChannel('SmartRoomApp', onMessageReceived: (m) => _onMsg(m.message))
      ..setNavigationDelegate(NavigationDelegate(
        onPageStarted: (_) => setState(() { _loading = true; _failed = false; }),
        onPageFinished: (_) => setState(() => _loading = false),
        onWebResourceError: (e) { if (e.isForMainFrame ?? true) setState(() { _failed = true; _loading = false; }); },
      ))
      ..loadRequest(Uri.parse(siteUrl));
  }

  // Messages from the page: hello / enroll / unenroll. The answer is always the phone's NFC state.
  Future<void> _onMsg(String raw) async {
    Map<String, dynamic> m;
    try { m = Map<String, dynamic>.from(jsonDecode(raw) as Map); } catch (_) { return; }
    Map<String, dynamic> st;
    switch (m['t']) {
      case 'enroll':
        st = await Native.enroll('${m['uid']}', '${m['key']}', '${m['tname']}', '${m['name'] ?? m['tname']}');
      case 'unenroll':
        st = await Native.unenroll();
      default:
        st = await Native.state();
    }
    await _c.runJavaScript('window.srApp&&window.srApp(${jsonEncode({...st, 't': 'state'})})');
  }

  Future<void> _back() async {
    if (await _c.canGoBack()) {
      await _c.goBack();
    } else {
      await SystemNavigator.pop();
    }
  }

  @override
  Widget build(BuildContext context) => PopScope(
        canPop: false,
        onPopInvokedWithResult: (didPop, _) { if (!didPop) _back(); },
        child: Scaffold(
          backgroundColor: const Color(0xFF0C171B),
          appBar: AppBar(
            toolbarHeight: 48,
            backgroundColor: const Color(0xFF13232A),
            foregroundColor: const Color(0xFFE5EEF1),
            title: const Text('SmartRoom', style: TextStyle(fontWeight: FontWeight.w700)),
            actions: [
              PopupMenuButton<String>(
                onSelected: (v) {
                  if (v == 'reload') _c.reload();
                  if (v == 'home') _c.loadRequest(Uri.parse(siteUrl));
                  if (v == 'admin') _c.loadRequest(Uri.parse('${siteUrl}admin.html'));
                  if (v == 'door') widget.onDoorMode();
                },
                itemBuilder: (_) => const [
                  PopupMenuItem(value: 'reload', child: Text('تحديث الصفحة')),
                  PopupMenuItem(value: 'home', child: Text('الصفحة الرئيسية')),
                  PopupMenuItem(value: 'admin', child: Text('صفحة الإدارة')),
                  PopupMenuItem(value: 'door', child: Text('جهاز باب القاعة (NFC)')),
                ],
              ),
            ],
          ),
          body: Stack(children: [
            WebViewWidget(controller: _c),
            if (_loading) const LinearProgressIndicator(minHeight: 3),
            if (_failed)
              Container(
                color: const Color(0xFF0C171B),
                alignment: Alignment.center,
                padding: const EdgeInsets.all(24),
                child: Column(mainAxisSize: MainAxisSize.min, children: [
                  const Icon(Icons.wifi_off, color: Color(0xFF9CB0B8), size: 64),
                  const SizedBox(height: 12),
                  const Text('تعذّر فتح المنصة. تحقق من الإنترنت.', textAlign: TextAlign.center, style: TextStyle(color: Color(0xFFE5EEF1), fontSize: 18)),
                  const SizedBox(height: 16),
                  FilledButton(onPressed: () => _c.reload(), child: const Text('إعادة المحاولة')),
                ]),
              ),
          ]),
        ),
      );
}
