import 'package:flutter/material.dart';

import 'door.dart';
import 'native.dart';
import 'web_shell.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const SmartRoomApp());
}

class SmartRoomApp extends StatelessWidget {
  const SmartRoomApp({super.key});
  @override
  Widget build(BuildContext context) => MaterialApp(
        title: 'SmartRoom',
        debugShowCheckedModeBanner: false,
        theme: ThemeData(colorSchemeSeed: const Color(0xFF2241AB), brightness: Brightness.dark, useMaterial3: true),
        builder: (context, child) => Directionality(textDirection: TextDirection.rtl, child: child!),
        home: const Boot(),
      );
}

/// A phone paired as a door reader opens straight on the door screen; otherwise the platform opens.
class Boot extends StatefulWidget {
  const Boot({super.key});
  @override
  State<Boot> createState() => _BootState();
}

enum _Mode { loading, web, setup, door }

class _BootState extends State<Boot> {
  _Mode _mode = _Mode.loading;
  String _door = '', _token = '', _room = '';
  bool _demo = false;

  @override
  void initState() {
    super.initState();
    _read();
  }

  Future<void> _read() async {
    final d = await Native.getPref('door'), t = await Native.getPref('token'), r = await Native.getPref('room'), dm = await Native.getPref('demo');
    if (!mounted) return;
    setState(() {
      if (d != null && t != null && r != null) {
        _door = d; _token = t; _room = r; _demo = dm == '1'; _mode = _Mode.door;
      } else {
        _mode = _Mode.web;
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    switch (_mode) {
      case _Mode.loading:
        return const Scaffold(backgroundColor: Color(0xFF0C171B), body: Center(child: CircularProgressIndicator()));
      case _Mode.web:
        return WebShell(onDoorMode: () => setState(() => _mode = _Mode.setup));
      case _Mode.setup:
        return PopScope(
          canPop: false,
          onPopInvokedWithResult: (didPop, _) { if (!didPop) setState(() => _mode = _Mode.web); },
          child: DoorSetup(onPaired: (d, t, r, dm) => setState(() { _door = d; _token = t; _room = r; _demo = dm; _mode = _Mode.door; })),
        );
      case _Mode.door:
        return DoorScreen(door: _door, token: _token, room: _room, demo: _demo, onUnpaired: () => setState(() => _mode = _Mode.web));
    }
  }
}
