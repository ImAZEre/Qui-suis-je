package fr.quisuisje.data

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

class DatabaseParserTest {
    @Test
    fun parsesUnionDatabaseWithUniqueIds() {
        val raw = databaseFile().readText()
        val database = DatabaseParser.parse(raw)

        assertEquals(400, database.anime.works.size)
        assertEquals("One Piece", database.anime.works.first().title)
        assertEquals(10, database.anime.works.first().characters.size)
        assertTrue(database.anime.works.any { it.title == "Studios Ghibli (Personnages Iconiques)" })
        assertTrue(database.anime.works.any { it.title == "20th Century Boys" })
        assertTrue(database.anime.works.any { it.title == "Chainsaw Man" })
        assertTrue(database.anime.works.any { it.title == "Chainsaw Man (Partie 2)" })
        assertEquals(10, database.anime.works.first { it.title == "Chainsaw Man" }.characters.size)

        val animeCount = database.anime.works.sumOf { it.characters.size }
        val historyCount = database.history.periods.sumOf { it.characters.size }
        val celebCount = database.celebrities.themes.sumOf { it.characters.size }
        assertEquals(2967, animeCount)
        assertEquals(250, historyCount)
        assertEquals(289, celebCount)
        assertEquals(5, database.history.periods.size)
        assertEquals(6, database.celebrities.themes.size)
        assertEquals(7, database.celebrities.filters.size)

        val alienor = database.history.periods
            .flatMap { it.characters }
            .single { it.name.contains("Aquitaine") }
        assertEquals("Aliénor d'Aquitaine", alienor.name)

        val ids = DatabaseParser.allIds(database)
        assertEquals(ids.size, ids.toSet().size)

        val characters = database.anime.works.flatMap { it.characters } +
            database.history.periods.flatMap { it.characters } +
            database.celebrities.themes.flatMap { it.characters }
        assertEquals(3506, characters.size)
        val withImage = characters.count { !it.imageUrl.isNullOrBlank() }
        val missing = characters.size - withImage
        assertTrue(
            "La plupart des personnages doivent avoir une URL de portrait, trouvé $withImage / ${characters.size} (manquants: $missing)",
            withImage >= 3390,
        )
        characters.filter { !it.imageUrl.isNullOrBlank() }.forEach { character ->
            assertTrue(character.imageUrl!!.startsWith("https://"))
        }
        characters.filter { it.name.endsWith(".") }.forEach { character ->
            throw AssertionError("Nom avec point final: ${character.name}")
        }
    }

    private fun databaseFile(): File {
        val candidates = listOf(
            File("src/main/assets/database.json"),
            File("app/src/main/assets/database.json"),
        )
        return candidates.first { it.exists() }
    }
}
