package fr.quisuisje.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.TextUnit
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import coil.compose.AsyncImage
import fr.quisuisje.data.PlayableCharacter
import fr.quisuisje.ui.theme.accentFor
import fr.quisuisje.ui.theme.initialsOf

@Composable
fun CharacterPortrait(
    character: PlayableCharacter,
    url: String?,
    modifier: Modifier = Modifier,
    initialsSize: TextUnit = 64.sp,
) {
    val shape = RoundedCornerShape(28.dp)
    Box(
        modifier = modifier
            .clip(shape)
            .background(accentFor(character.accentSeed)),
        contentAlignment = Alignment.Center,
    ) {
        Text(
            text = initialsOf(character.name),
            color = Color.White,
            fontSize = initialsSize,
            fontWeight = FontWeight.Black,
        )
        if (!url.isNullOrBlank()) {
            AsyncImage(
                model = url,
                contentDescription = character.name,
                modifier = Modifier.fillMaxSize(),
                contentScale = ContentScale.Crop,
            )
        }
    }
}
