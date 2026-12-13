package dz.smartroom.smartroom

import android.content.Intent
import android.content.pm.PackageManager
import android.nfc.NfcAdapter
import android.nfc.Tag
import android.nfc.tech.IsoDep
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.provider.Settings
import android.view.WindowManager
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.EventChannel
import io.flutter.plugin.common.MethodChannel
import java.security.SecureRandom

class MainActivity : FlutterActivity(), NfcAdapter.ReaderCallback {
    private var tapSink: EventChannel.EventSink? = null
    private var readerRoom: String? = null
    private val main = Handler(Looper.getMainLooper())
    private val rnd = SecureRandom()

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        val messenger = flutterEngine.dartExecutor.binaryMessenger
        MethodChannel(messenger, "smartroom/native").setMethodCallHandler { call, result ->
            try {
                val p = Store.prefs(this)
                when (call.method) {
                    "getPref" -> result.success(p.getString(call.argument<String>("k"), null))
                    "setPref" -> {
                        val k = call.argument<String>("k")!!
                        val v = call.argument<String>("v")
                        p.edit().apply { if (v == null) remove(k) else putString(k, v) }.apply()
                        result.success(null)
                    }
                    "state" -> result.success(state())
                    "enroll" -> {
                        p.edit()
                            .putString("t_uid", call.argument<String>("uid"))
                            .putString("t_key", call.argument<String>("key"))
                            .putString("t_tname", call.argument<String>("tname"))
                            .putString("t_name", call.argument<String>("name"))
                            .commit()
                        result.success(state())
                    }
                    "unenroll" -> {
                        p.edit().remove("t_uid").remove("t_key").remove("t_tname").remove("t_name").commit()
                        result.success(state())
                    }
                    "keepOn" -> {
                        if (call.argument<Boolean>("on") == true) window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                        else window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                        result.success(null)
                    }
                    "startReader" -> {
                        readerRoom = call.argument<String>("room")
                        enableReader()
                        result.success(null)
                    }
                    "stopReader" -> {
                        readerRoom = null
                        NfcAdapter.getDefaultAdapter(this)?.disableReaderMode(this)
                        result.success(null)
                    }
                    "nfcSettings" -> {
                        startActivity(Intent(Settings.ACTION_NFC_SETTINGS))
                        result.success(null)
                    }
                    else -> result.notImplemented()
                }
            } catch (e: Exception) {
                result.error("native", e.message, null)
            }
        }
        EventChannel(messenger, "smartroom/taps").setStreamHandler(object : EventChannel.StreamHandler {
            override fun onListen(arguments: Any?, events: EventChannel.EventSink?) { tapSink = events }
            override fun onCancel(arguments: Any?) { tapSink = null }
        })
    }

    private fun state(): Map<String, Any?> {
        val a = NfcAdapter.getDefaultAdapter(this)
        val p = Store.prefs(this)
        val ver = try { packageManager.getPackageInfo(packageName, 0).versionName } catch (e: Exception) { null }
        return mapOf(
            "nfc" to (a != null),
            "enabled" to (a?.isEnabled == true),
            "hce" to packageManager.hasSystemFeature(PackageManager.FEATURE_NFC_HOST_CARD_EMULATION),
            "enrolled" to (p.getString("t_uid", null) != null && p.getString("t_key", null) != null),
            "tname" to p.getString("t_tname", null),
            "ver" to ver,
        )
    }

    private fun enableReader() {
        val a = NfcAdapter.getDefaultAdapter(this) ?: return
        val flags = NfcAdapter.FLAG_READER_NFC_A or NfcAdapter.FLAG_READER_NFC_B or
            NfcAdapter.FLAG_READER_SKIP_NDEF_CHECK or NfcAdapter.FLAG_READER_NO_PLATFORM_SOUNDS
        a.enableReaderMode(this, this, flags, Bundle().apply { putInt(NfcAdapter.EXTRA_READER_PRESENCE_CHECK_DELAY, 250) })
    }

    override fun onResume() {
        super.onResume()
        if (readerRoom != null) enableReader()
    }

    override fun onPause() {
        super.onPause()
        if (readerRoom != null) NfcAdapter.getDefaultAdapter(this)?.disableReaderMode(this)
    }

    // Door phone: a teacher's phone was tapped (binder thread).
    override fun onTagDiscovered(tag: Tag) {
        val room = readerRoom ?: return
        val iso = IsoDep.get(tag)
        if (iso == null) { emit(mapOf("ok" to false, "err" to "notphone")); return }
        try {
            iso.connect()
            iso.timeout = 3000
            if (!Proto.isOk(iso.transceive(Proto.selectApdu()))) { emit(mapOf("ok" to false, "err" to "noapp")); return }
            val nonce = ByteArray(16).also { rnd.nextBytes(it) }
            val r = iso.transceive(Proto.checkApdu(nonce, room))
            if (Proto.status(r) == 0x6A82) { emit(mapOf("ok" to false, "err" to "notenrolled")); return }
            val a = Proto.parseAnswer(r)
            if (a == null) { emit(mapOf("ok" to false, "err" to "proto")); return }
            emit(mapOf("ok" to true, "nonce" to Proto.toHex(nonce), "uid" to Proto.toHex(a.uid), "mac" to Proto.toHex(a.mac)))
        } catch (e: Exception) {
            emit(mapOf("ok" to false, "err" to "io"))
        } finally {
            try { iso.close() } catch (e: Exception) {}
        }
    }

    private fun emit(m: Map<String, Any?>) { main.post { tapSink?.success(m) } }
}
