import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:smartroom/api.dart';

void main() {
  test('checkin posts the tap to the door function and parses the answer', () async {
    late Map<String, dynamic> sent;
    final api = DoorApi(MockClient((req) async {
      expect(req.url.path, '/functions/v1/door');
      expect(req.headers['apikey'], isNotEmpty);
      sent = jsonDecode(req.body) as Map<String, dynamic>;
      return http.Response(jsonEncode({'ok': true, 'teacher': 'Bendani', 'name': 'أحمد بن داني', 'room': 'B8'}), 200,
          headers: {'content-type': 'application/json; charset=utf-8'});
    }));
    final r = await api.checkin('d1', 'tok', 'aa' * 16, 'bb' * 16, 'cc' * 32);
    expect(sent, {'action': 'checkin', 'door': 'd1', 'token': 'tok', 'nonce': 'aa' * 16, 'uid': 'bb' * 16, 'mac': 'cc' * 32});
    expect(r.ok, isTrue);
    expect(r.body['name'], 'أحمد بن داني');
  });

  test('pair upper-cases the code; 404 is an error', () async {
    late Map<String, dynamic> sent;
    final api = DoorApi(MockClient((req) async {
      sent = jsonDecode(req.body) as Map<String, dynamic>;
      return http.Response('{"error":"code"}', 404);
    }));
    final r = await api.pair(' ab12cd34 ');
    expect(sent['code'], 'AB12CD34');
    expect(r.ok, isFalse);
    expect(r.error, 'code');
  });

  test('network failure gives status 0 and error net', () async {
    final api = DoorApi(MockClient((req) async => throw Exception('offline')));
    final r = await api.info('d', 't');
    expect(r.status, 0);
    expect(r.error, 'net');
  });

  test('reason messages', () {
    expect(reasonMsg('time').ar, contains('خارج وقت'));
    expect(reasonMsg('room', rooms: ['A1']).ar, contains('A1'));
    expect(reasonMsg('notenrolled').fr, contains('non activée'));
    expect(reasonMsg('whatever').ar, isNotEmpty);
  });

  test('session line and current/next session', () {
    final today = [
      {'code': 'ANUM1', 'kind': 'td', 's': 1, 'start': '08:00', 'end': '09:30'},
      {'code': 'PS', 'kind': 'lec', 's': 4, 'start': '13:30', 'end': '15:00'},
    ];
    expect(sessionLine(today[0]), 'ANUM1 · أعمال موجهة · 08:00–09:30');
    expect(sessionLine(today[1], fr: true), 'PS · Cours · 13:30–15:00');
    expect(currentOrNext(today, 8 * 60 + 10)?['code'], 'ANUM1');
    expect(currentOrNext(today, 10 * 60)?['code'], 'PS');
    expect(currentOrNext(today, 16 * 60), isNull);
  });
}
