import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:smartroom/door.dart';

void main() {
  testWidgets('door result card shows the teacher name and the room', (t) async {
    await t.pumpWidget(const MaterialApp(
      home: Scaffold(body: ResultCard(ok: true, title: 'Ahmed BENDANI', room: 'B8', line: 'ANUM1 · أعمال موجهة · 08:00–09:30', sub: 'Bienvenue')),
    ));
    expect(find.text('Ahmed BENDANI'), findsOneWidget);
    expect(find.textContaining('B8'), findsWidgets);
  });
}
