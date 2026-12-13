package dz.smartroom.smartroom

import android.nfc.cardemulation.HostApduService
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.widget.Toast

/** Teacher's phone: answers the door phone with a signature made with this phone's secret key. */
class SrHceService : HostApduService() {
    override fun processCommandApdu(commandApdu: ByteArray, extras: Bundle?): ByteArray {
        if (Proto.isSelect(commandApdu)) return Proto.OK
        val c = Proto.parseCheck(commandApdu) ?: return Proto.UNKNOWN
        val p = Store.prefs(this)
        val uid = p.getString("t_uid", null)
        val key = p.getString("t_key", null)
        if (uid == null || key == null) return Proto.NOT_ENROLLED
        val out = try {
            Proto.answer(Proto.uuidBytes(uid), Proto.mac(Proto.hex(key), c.nonce, c.room))
        } catch (e: Exception) {
            return Proto.UNKNOWN
        }
        val room = c.room
        Handler(Looper.getMainLooper()).post {
            Toast.makeText(applicationContext, getString(R.string.hce_done, room), Toast.LENGTH_LONG).show()
        }
        return out
    }

    override fun onDeactivated(reason: Int) {}
}
