package fr.quisuisje.data

import android.content.Context

class CatalogRepository(context: Context) {
    val database: GameDatabase = context.assets.open("database.json").bufferedReader().use { reader ->
        DatabaseParser.parse(reader.readText())
    }

    fun animeCharacters(workIds: Set<String>?): List<PlayableCharacter> {
        val works = if (workIds == null) {
            database.anime.works
        } else {
            database.anime.works.filter { it.id in workIds }
        }
        return works.flatMap { work ->
            work.characters.map { raw ->
                raw.toPlayable(work.title, ImageSource.ANIME)
            }
        }
    }

    fun historyCharacters(periodIds: Set<String>?): List<PlayableCharacter> {
        val periods = if (periodIds == null) {
            database.history.periods
        } else {
            database.history.periods.filter { it.id in periodIds }
        }
        return periods.flatMap { period ->
            period.characters.map { raw ->
                raw.toPlayable(period.title, ImageSource.WIKIPEDIA)
            }
        }
    }

    fun celebrityCharacters(filterIds: Set<String>?): List<PlayableCharacter> {
        val all = database.celebrities.themes.flatMap { theme ->
            theme.characters.map { raw -> raw to theme.title }
        }
        val selected = if (filterIds == null) {
            all
        } else {
            all.filter { (raw, _) -> raw.tags.any { it in filterIds } }
        }
        return selected.map { (raw, title) ->
            raw.toPlayable(title, ImageSource.WIKIPEDIA)
        }
    }

    private fun RawCharacter.toPlayable(groupTitle: String, source: ImageSource): PlayableCharacter {
        return PlayableCharacter(
            id = id,
            name = name,
            groupTitle = groupTitle,
            imageQuery = imageQuery,
            wikiTitle = wikiTitle,
            imageUrl = imageUrl?.takeIf { it.isNotBlank() },
            imageSource = source,
            accentSeed = id.hashCode(),
        )
    }
}
