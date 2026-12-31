package fr.quisuisje.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

val Night = Color(0xFF12081F)
val CardNight = Color(0xFF22143A)
val Violet = Color(0xFF8B5CF6)
val Pink = Color(0xFFF472B6)
val Gold = Color(0xFFFFD166)
val Mint = Color(0xFF34D399)
val Coral = Color(0xFFFB7185)
val Ink = Color(0xFFF8F5FF)
val Muted = Color(0xFFC4B5D8)

private val scheme = darkColorScheme(
    primary = Violet,
    onPrimary = Color.White,
    secondary = Pink,
    background = Night,
    surface = CardNight,
    onBackground = Ink,
    onSurface = Ink,
    tertiary = Gold,
)

@Composable
fun QuiSuisJeTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = scheme,
        content = content,
    )
}

fun accentFor(seed: Int): Color {
    val palette = listOf(
        Color(0xFF7C3AED),
        Color(0xFFDB2777),
        Color(0xFF0891B2),
        Color(0xFFD97706),
        Color(0xFF059669),
        Color(0xFF4F46E5),
        Color(0xFFE11D48),
    )
    val index = (seed and Int.MAX_VALUE) % palette.size
    return palette[index]
}

fun initialsOf(name: String): String {
    val parts = name
        .replace("(", " ")
        .replace(")", " ")
        .split(" ", "-", "’", "'")
        .map { it.trim() }
        .filter { it.isNotEmpty() && it[0].isLetter() }
    return when {
        parts.isEmpty() -> "?"
        parts.size == 1 -> parts[0].take(2).uppercase()
        else -> "${parts.first().first()}${parts.last().first()}".uppercase()
    }
}
