package dz.smartroom.smartroom

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class ProtoTest {
    private val key = Proto.hex("000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f")
    private val nonce = Proto.hex("000102030405060708090a0b0c0d0e0f")

    @Test fun macMatchesTheServerVector() {
        assertEquals("f30eced8c14f7ee3965f11b394232023220de73b30ecf2386983160cd235ab9d", Proto.toHex(Proto.mac(key, nonce, "B8")))
        assertEquals("863175d8c3aa52d313f02c5f3526571cd38328b8806d788756987675d85beac6", Proto.toHex(Proto.mac(key, nonce, "AMPHI 1")))
    }

    @Test fun selectIsRecognised() {
        assertTrue(Proto.isSelect(Proto.selectApdu()))
        assertEquals(false, Proto.isSelect(byteArrayOf(0x00, 0xA4.toByte(), 0x04, 0x00, 0x07, 1, 2, 3, 4, 5, 6, 7, 0)))
    }

    @Test fun checkRoundTrip() {
        for (room in listOf("B8", "AMPHI 1", "مخبر 3")) {
            val c = Proto.parseCheck(Proto.checkApdu(nonce, room))!!
            assertArrayEquals(nonce, c.nonce)
            assertEquals(room, c.room)
        }
        assertNull(Proto.parseCheck(Proto.selectApdu()))
    }

    @Test fun answerRoundTrip() {
        val uid = Proto.uuidBytes("11111111-2222-3333-4444-555555555555")
        val mac = Proto.mac(key, nonce, "B8")
        val a = Proto.parseAnswer(Proto.answer(uid, mac))!!
        assertEquals("11111111222233334444555555555555", Proto.toHex(a.uid))
        assertArrayEquals(mac, a.mac)
        assertNull(Proto.parseAnswer(Proto.NOT_ENROLLED))
        assertEquals(0x6A82, Proto.status(Proto.NOT_ENROLLED))
    }
}
