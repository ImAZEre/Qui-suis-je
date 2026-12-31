package fr.quisuisje.game

import fr.quisuisje.data.ImageSource
import fr.quisuisje.data.PlayableCharacter
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.random.Random

class CharacterDeckTest {
    @Test
    fun shuffleDrawsEveryCharacterOnceBeforeRepeating() {
        val characters = sample(12)
        val deck = CharacterDeck(characters, Random(7))
        val firstCycle = List(characters.size) { deck.draw().id }
        assertEquals(characters.size, firstCycle.toSet().size)
        assertEquals(characters.map { it.id }.toSet(), firstCycle.toSet())
        assertEquals(0, deck.remainingInCycle)
    }

    @Test
    fun newCycleStartsOnlyAfterTheListIsExhausted() {
        val characters = sample(5)
        val deck = CharacterDeck(characters, Random(3))
        repeat(characters.size) { deck.draw() }
        val next = deck.draw()
        assertTrue(characters.any { it.id == next.id })
        assertEquals(1, deck.completedCycles)
        val rest = List(characters.size - 1) { deck.draw().id }
        assertEquals(characters.size - 1, rest.toSet().size)
        assertFalse(next.id in rest)
    }

    @Test
    fun peekUpcomingDoesNotConsumeCards() {
        val deck = CharacterDeck(sample(6), Random(1))
        val peeked = deck.peekUpcoming(3).map { it.id }
        assertEquals(3, peeked.size)
        assertEquals(peeked.first(), deck.draw().id)
        assertEquals(peeked.drop(1), deck.peekUpcoming(2).map { it.id })
    }

    private fun sample(count: Int): List<PlayableCharacter> = List(count) { index ->
        PlayableCharacter(
            id = "c$index",
            name = "Perso $index",
            groupTitle = "Test",
            imageQuery = "Perso $index",
            wikiTitle = "Perso $index",
            imageSource = ImageSource.WIKIPEDIA,
            accentSeed = index,
        )
    }
}
