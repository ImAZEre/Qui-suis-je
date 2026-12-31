package fr.quisuisje.ui.screens

import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.scale
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp
import fr.quisuisje.data.PlayMode
import fr.quisuisje.ui.theme.Gold
import fr.quisuisje.ui.theme.Night

@Composable
fun CountdownScreen(value: Int, mode: PlayMode) {
    val scale by animateFloatAsState(targetValue = 1f + (3 - value) * 0.04f, label = "countdown")
    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(Night),
        contentAlignment = Alignment.Center,
    ) {
        Column(horizontalAlignment = Alignment.CenterHorizontally) {
            Text(
                text = if (mode == PlayMode.FOREHEAD) "Pose le téléphone sur le front" else "Prépare-toi",
                color = Color.White.copy(alpha = 0.8f),
                fontSize = 18.sp,
            )
            Text(
                text = value.toString(),
                color = Gold,
                fontSize = 120.sp,
                fontWeight = FontWeight.Black,
                modifier = Modifier.scale(scale),
            )
        }
    }
}
