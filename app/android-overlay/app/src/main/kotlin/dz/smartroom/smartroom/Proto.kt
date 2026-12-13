package dz.smartroom.smartroom

import javax.crypto.Mac
import javax.crypto.spec.SecretKeySpec

/**
 * SmartRoom door check-in over NFC (ISO 7816 APDUs between two Android phones).
 * Door -> SELECT AID F0534D524F4F4D, then CHECK 80 10 00 00 Lc [nonce 16][room UTF-8] 00.
 * Teacher -> [uid 16][HMAC-SHA256(key, "SR1" + nonce + room) 32] 90 00, or 6A 82 when not enrolled.
 */
object Proto {
    val AID: ByteArray = hex("F0534D524F4F4D")
    val OK: ByteArray = byteArrayOf(0x90.toByte(), 0x00)
    val NOT_ENROLLED: ByteArray = byteArrayOf(0x6A, 0x82.toByte())
    val UNKNOWN: ByteArray = byteArrayOf(0x6D, 0x00)
    private const val NONCE = 16

    fun selectApdu(): ByteArray = byteArrayOf(0x00, 0xA4.toByte(), 0x04, 0x00, AID.size.toByte()) + AID + byteArrayOf(0x00)

    fun isSelect(c: ByteArray): Boolean =
        c.size >= 5 + AID.size && c[0] == 0x00.toByte() && c[1] == 0xA4.toByte() && c[2] == 0x04.toByte() &&
            (c[4].toInt() and 0xFF) == AID.size && c.copyOfRange(5, 5 + AID.size).contentEquals(AID)

    fun checkApdu(nonce: ByteArray, room: String): ByteArray {
        val data = nonce + room.toByteArray(Charsets.UTF_8)
        require(nonce.size == NONCE && data.size <= 255) { "bad check" }
        return byteArrayOf(0x80.toByte(), 0x10, 0x00, 0x00, data.size.toByte()) + data + byteArrayOf(0x00)
    }

    class Check(val nonce: ByteArray, val room: String)

    fun parseCheck(c: ByteArray): Check? {
        if (c.size < 5 + NONCE || c[0] != 0x80.toByte() || c[1] != 0x10.toByte()) return null
        val lc = c[4].toInt() and 0xFF
        if (lc < NONCE || c.size < 5 + lc) return null
        val data = c.copyOfRange(5, 5 + lc)
        return Check(data.copyOfRange(0, NONCE), String(data.copyOfRange(NONCE, data.size), Charsets.UTF_8))
    }

    fun mac(key: ByteArray, nonce: ByteArray, room: String): ByteArray {
        val m = Mac.getInstance("HmacSHA256")
        m.init(SecretKeySpec(key, "HmacSHA256"))
        m.update("SR1".toByteArray(Charsets.US_ASCII))
        m.update(nonce)
        m.update(room.toByteArray(Charsets.UTF_8))
        return m.doFinal()
    }

    fun answer(uid: ByteArray, mac: ByteArray): ByteArray = uid + mac + OK

    class Answer(val uid: ByteArray, val mac: ByteArray)

    fun parseAnswer(r: ByteArray): Answer? {
        if (r.size != 16 + 32 + 2 || !isOk(r)) return null
        return Answer(r.copyOfRange(0, 16), r.copyOfRange(16, 48))
    }

    fun isOk(r: ByteArray): Boolean = r.size >= 2 && r[r.size - 2] == 0x90.toByte() && r[r.size - 1] == 0x00.toByte()

    fun status(r: ByteArray): Int = if (r.size >= 2) ((r[r.size - 2].toInt() and 0xFF) shl 8) or (r[r.size - 1].toInt() and 0xFF) else 0

    fun hex(s: String): ByteArray = ByteArray(s.length / 2) { s.substring(it * 2, it * 2 + 2).toInt(16).toByte() }

    fun toHex(b: ByteArray): String = b.joinToString("") { "%02x".format(it.toInt() and 0xFF) }

    fun uuidBytes(u: String): ByteArray = hex(u.replace("-", ""))
}
