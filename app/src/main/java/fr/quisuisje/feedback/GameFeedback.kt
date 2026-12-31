package fr.quisuisje.feedback

import android.content.Context
import android.media.AudioAttributes
import android.media.SoundPool
import android.os.Build
import android.os.VibrationEffect
import android.os.Vibrator
import android.os.VibratorManager
import fr.quisuisje.R

class GameFeedback(context: Context) {
    private val appContext = context.applicationContext
    private val soundPool = SoundPool.Builder()
        .setMaxStreams(4)
        .setAudioAttributes(
            AudioAttributes.Builder()
                .setUsage(AudioAttributes.USAGE_GAME)
                .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION)
                .build(),
        )
        .build()

    private val countdownId = soundPool.load(appContext, R.raw.countdown, 1)
    private val goId = soundPool.load(appContext, R.raw.countdown_go, 1)
    private val successId = soundPool.load(appContext, R.raw.success, 1)
    private val skipId = soundPool.load(appContext, R.raw.skip, 1)

    private val vibrator: Vibrator? = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
        val manager = appContext.getSystemService(VibratorManager::class.java)
        manager?.defaultVibrator
    } else {
        @Suppress("DEPRECATION")
        appContext.getSystemService(Vibrator::class.java)
    }

    fun countdownTick() {
        play(countdownId)
        vibrate(40)
    }

    fun countdownGo() {
        play(goId)
        vibrate(80)
    }

    fun success() {
        play(successId)
        vibrate(70)
    }

    fun skip() {
        play(skipId)
        vibrate(35)
    }

    fun release() {
        soundPool.release()
    }

    private fun play(soundId: Int) {
        if (soundId != 0) {
            soundPool.play(soundId, 1f, 1f, 1, 0, 1f)
        }
    }

    private fun vibrate(durationMs: Long) {
        val vibrator = vibrator ?: return
        if (!vibrator.hasVibrator()) return
        vibrator.vibrate(VibrationEffect.createOneShot(durationMs, VibrationEffect.DEFAULT_AMPLITUDE))
    }
}
