package fr.quisuisje.game

/**
 * One forehead gesture scores once.
 * Screen facing the other players: tilt down drives gravity Z negative (Trouvé),
 * tilt up drives gravity Z positive (Passer). The phone must return near neutral
 * before another tilt can score.
 */
class TiltDetector(
    private val trigger: Float = 6.4f,
    private val neutral: Float = 3.2f,
) {
    enum class Gesture { FOUND, PASS }

    private var armed = true

    fun onGravityZ(z: Float): Gesture? {
        if (armed) {
            when {
                z <= -trigger -> {
                    armed = false
                    return Gesture.FOUND
                }
                z >= trigger -> {
                    armed = false
                    return Gesture.PASS
                }
            }
        } else if (kotlin.math.abs(z) <= neutral) {
            armed = true
        }
        return null
    }

    fun reset() {
        armed = true
    }
}
