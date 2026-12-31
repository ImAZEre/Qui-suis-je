package fr.quisuisje.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import fr.quisuisje.data.CategoryKind
import fr.quisuisje.ui.theme.Gold
import fr.quisuisje.ui.theme.Ink
import fr.quisuisje.ui.theme.Muted
import fr.quisuisje.ui.theme.Night

@Composable
fun HomeScreen(onCategory: (CategoryKind) -> Unit) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(
                Brush.verticalGradient(listOf(Color(0xFF2A1050), Night, Color(0xFF0B0614))),
            )
            .verticalScroll(rememberScrollState())
            .padding(24.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp),
    ) {
        Spacer(Modifier.height(12.dp))
        Text("QUI SUIS-JE ?", color = Gold, fontSize = 18.sp, fontWeight = FontWeight.Bold, letterSpacing = 3.sp)
        Text(
            "Fais deviner le personnage.\nUn téléphone, deux esprits.",
            color = Ink,
            fontSize = 30.sp,
            fontWeight = FontWeight.Black,
            lineHeight = 36.sp,
        )
        Text(
            "Choisis une catégorie, un mode, puis lance le chrono.",
            color = Muted,
            fontSize = 16.sp,
        )
        Spacer(Modifier.height(8.dp))
        CategoryCard(
            title = "Animes & Mangas",
            subtitle = "Tous les univers, ou une sélection d’œuvres",
            colors = listOf(Color(0xFF7C3AED), Color(0xFFDB2777)),
            onClick = { onCategory(CategoryKind.ANIME) },
        )
        CategoryCard(
            title = "Personnages historiques",
            subtitle = "De l’Antiquité au XXe siècle",
            colors = listOf(Color(0xFFB45309), Color(0xFFF59E0B)),
            onClick = { onCategory(CategoryKind.HISTORY) },
        )
        CategoryCard(
            title = "Célébrités actuelles",
            subtitle = "Tech, cinéma, musique, sport, internet…",
            colors = listOf(Color(0xFF0F766E), Color(0xFF22D3EE)),
            onClick = { onCategory(CategoryKind.CELEBRITY) },
        )
    }
}

@Composable
private fun CategoryCard(
    title: String,
    subtitle: String,
    colors: List<Color>,
    onClick: () -> Unit,
) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(28.dp))
            .background(Brush.linearGradient(colors))
            .clickable(onClick = onClick)
            .padding(22.dp),
    ) {
        Text(title, color = Color.White, fontSize = 24.sp, fontWeight = FontWeight.Black)
        Spacer(Modifier.height(6.dp))
        Text(subtitle, color = Color.White.copy(alpha = 0.9f), fontSize = 15.sp)
    }
}
