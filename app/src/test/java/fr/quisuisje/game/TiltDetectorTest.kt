package fr.quisuisje.game

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class TiltDetectorTest {
    @Test
    fun oneTiltScoresOnceUntilNeutral() {
        val detector = TiltDetector()
        assertEquals(TiltDetector.Gesture.FOUND, detector.onGravityZ(-8f))
        assertNull(detector.onGravityZ(-9f))
        assertNull(detector.onGravityZ(-7f))
        assertNull(detector.onGravityZ(0f))
        assertEquals(TiltDetector.Gesture.PASS, detector.onGravityZ(8f))
        assertNull(detector.onGravityZ(9f))
    }
}
