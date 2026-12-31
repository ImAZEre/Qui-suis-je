package fr.quisuisje.data

import kotlinx.serialization.json.Json

object DatabaseParser {
    private val json = Json {
        ignoreUnknownKeys = true
        isLenient = false
    }

    fun parse(raw: String): GameDatabase = json.decodeFromString(GameDatabase.serializer(), raw)

    fun allIds(database: GameDatabase): List<String> {
        val ids = mutableListOf<String>()
        database.anime.works.forEach { work ->
            ids += work.id
            work.characters.forEach { ids += it.id }
        }
        database.history.periods.forEach { period ->
            period.characters.forEach { ids += it.id }
        }
        database.celebrities.themes.forEach { theme ->
            theme.characters.forEach { ids += it.id }
        }
        return ids
    }
}
