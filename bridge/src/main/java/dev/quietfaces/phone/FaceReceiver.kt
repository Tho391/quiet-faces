package dev.quietfaces.phone

import android.os.ParcelFileDescriptor
import androidx.wear.watchfacepush.WatchFacePushManagerFactory
import com.google.android.gms.wearable.MessageEvent
import com.google.android.gms.wearable.Wearable
import com.google.android.gms.wearable.WearableListenerService
import kotlinx.coroutines.runBlocking
import java.io.File

class FaceReceiver : WearableListenerService() {
    override fun onMessageReceived(event: MessageEvent) {
        if (event.path != "/quietfaces/install") return
        val name = event.data.toString(Charsets.UTF_8)
        val response = try {
            require(name.matches(Regex("[a-z]+(_(gold|ice))?"))) { "Invalid face name" }
            val token = assets.open("faces/$name.token").bufferedReader().use { it.readText().trim() }
            val apk = File(cacheDir, "pending-face.apk")
            try {
                assets.open("faces/$name.apk").use { input -> apk.outputStream().use { input.copyTo(it) } }
                runBlocking {
                    val manager = WatchFacePushManagerFactory.createWatchFacePushManager(this@FaceReceiver)
                    val current = manager.listWatchFaces().installedWatchFaceDetails.firstOrNull()
                    ParcelFileDescriptor.open(apk, ParcelFileDescriptor.MODE_READ_ONLY).use { fd ->
                        if (current == null) manager.addWatchFace(fd, token)
                        else manager.updateWatchFace(current.slotId, fd, token)
                    }
                }
                "Installed $name. If it is not active, select Quiet Faces on the watch."
            } finally { apk.delete() }
        } catch (e: Exception) {
            "Could not install $name: ${e.message ?: e.javaClass.simpleName}"
        }
        Wearable.getMessageClient(this).sendMessage(event.sourceNodeId, "/quietfaces/result", response.toByteArray())
    }
}
