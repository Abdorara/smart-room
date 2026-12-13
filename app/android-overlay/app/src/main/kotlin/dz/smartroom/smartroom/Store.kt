package dz.smartroom.smartroom

import android.content.Context
import android.content.SharedPreferences

/** App-private storage shared by the Flutter side (via MainActivity) and the HCE service. */
object Store {
    private const val FILE = "smartroom"
    fun prefs(c: Context): SharedPreferences = c.getSharedPreferences(FILE, Context.MODE_PRIVATE)
}
