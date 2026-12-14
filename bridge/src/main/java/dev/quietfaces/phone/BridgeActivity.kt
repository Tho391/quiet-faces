package dev.quietfaces.phone

import android.app.Activity
import android.content.pm.PackageManager
import android.os.Bundle
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView
import androidx.wear.watchfacepush.WatchFacePushManagerFactory
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.cancel
import kotlinx.coroutines.launch

class BridgeActivity : Activity() {
    private val scope = CoroutineScope(Dispatchers.Main)
    private lateinit var status: TextView
    private val activationPermission = "com.google.wear.permission.SET_PUSHED_WATCH_FACE_AS_ACTIVE"

    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        val layout = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(28, 48, 28, 16)
        }
        status = TextView(this).apply {
            text = "Choose a face on your phone. Then activate it here, or select it in the watch face picker."
            textSize = 16f
        }
        layout.addView(status)
        layout.addView(Button(this).apply {
            text = "Activate face"
            setOnClickListener {
                if (checkSelfPermission(activationPermission) != PackageManager.PERMISSION_GRANTED) {
                    requestPermissions(arrayOf(activationPermission), 1)
                } else activate()
            }
        })
        setContentView(layout)
    }

    override fun onRequestPermissionsResult(code: Int, permissions: Array<out String>, results: IntArray) {
        super.onRequestPermissionsResult(code, permissions, results)
        if (code == 1 && results.firstOrNull() == PackageManager.PERMISSION_GRANTED) activate()
        else status.text = "Permission unavailable. Select the face in the watch face picker."
    }

    private fun activate() {
        scope.launch {
            try {
                val manager = WatchFacePushManagerFactory.createWatchFacePushManager(this@BridgeActivity)
                val face = manager.listWatchFaces().installedWatchFaceDetails.firstOrNull()
                if (face == null) status.text = "Send a face from the phone first."
                else {
                    manager.setWatchFaceAsActive(face.slotId)
                    status.text = "Face activated. You can switch it from the phone while it stays active."
                }
            } catch (e: Exception) {
                status.text = "Select Quiet Faces in the watch face picker. ${e.message.orEmpty()}"
            }
        }
    }

    override fun onDestroy() { scope.cancel(); super.onDestroy() }
}
