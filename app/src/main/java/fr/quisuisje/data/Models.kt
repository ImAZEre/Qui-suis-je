package fr.quisuisje.data

import kotlinx.serialization.Serializable

@Serializable
data class GameDatabase(
    val anime: AnimeCatalog,
    val history: HistoryCatalog,
    val celebrities: CelebrityCatalog,
)

@Serializable
data class AnimeCatalog(
    val works: List<WorkGroup>,
)

@Serializable
data class HistoryCatalog(
    val periods: List<NamedGroup>,
)

@Serializable
data class CelebrityCatalog(
    val themes: List<NamedGroup>,
    val filters: List<CelebrityFilter>,
)

@Serializable
data class CelebrityFilter(
    val id: String,
    val title: String,
    val match: String,
)

@Serializable
data class WorkGroup(
    val id: String,
    val title: String,
    val characters: List<RawCharacter>,
)

@Serializable
data class NamedGroup(
    val id: String,
    val title: String,
    val characters: List<RawCharacter>,
)

@Serializable
data class RawCharacter(
    val id: String,
    val name: String,
    val imageQuery: String,
    val wikiTitle: String,
    val imageUrl: String? = null,
    val tags: List<String> = emptyList(),
)

enum class CategoryKind {
    ANIME,
    HISTORY,
    CELEBRITY,
}

enum class PlayMode {
    FOREHEAD,
    FACE_TO_FACE,
}

enum class ImageSource {
    ANIME,
    WIKIPEDIA,
}

data class PlayableCharacter(
    val id: String,
    val name: String,
    val groupTitle: String,
    val imageQuery: String,
    val wikiTitle: String,
    val imageUrl: String? = null,
    val imageSource: ImageSource,
    val accentSeed: Int,
)

data class RoundResult(
    val character: PlayableCharacter,
    val found: Boolean,
)
