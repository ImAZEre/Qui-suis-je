package fr.quisuisje.game

import fr.quisuisje.data.PlayableCharacter
import kotlin.random.Random

/**
 * Draws each character once before any card can return.
 * When the chosen list is exhausted, a new shuffled cycle begins.
 * The first card of a new cycle is not the card that just ended the previous one,
 * when the list has more than one character.
 */
class CharacterDeck(
    characters: List<PlayableCharacter>,
    private val random: Random = Random.Default,
) {
    private val source: List<PlayableCharacter> = characters.distinctBy { it.id }
    private val queue = ArrayDeque<PlayableCharacter>()
    private var lastDrawnId: String? = null
    private var cyclesCompleted: Int = 0

    val size: Int get() = source.size
    val remainingInCycle: Int get() = queue.size
    val completedCycles: Int get() = cyclesCompleted

    init {
        require(source.isNotEmpty()) { "La liste de personnages est vide." }
        refill(avoidId = null)
    }

    fun draw(): PlayableCharacter {
        if (queue.isEmpty()) {
            cyclesCompleted += 1
            refill(avoidId = lastDrawnId)
        }
        val next = queue.removeFirst()
        lastDrawnId = next.id
        return next
    }

    /** Next cards that would be drawn, without consuming them. Does not start a new cycle. */
    fun peekUpcoming(count: Int): List<PlayableCharacter> {
        if (count <= 0) return emptyList()
        return queue.take(count)
    }

    private fun refill(avoidId: String?) {
        val shuffled = source.shuffled(random).toMutableList()
        if (avoidId != null && shuffled.size > 1 && shuffled.first().id == avoidId) {
            val swapWith = shuffled.indexOfFirst { it.id != avoidId }
            if (swapWith > 0) {
                val first = shuffled[0]
                shuffled[0] = shuffled[swapWith]
                shuffled[swapWith] = first
            }
        }
        queue.clear()
        queue.addAll(shuffled)
    }
}
