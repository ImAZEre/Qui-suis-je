package fr.quisuisje.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import fr.quisuisje.data.PlayableCharacter
import fr.quisuisje.ui.GameUiState
import fr.quisuisje.ui.components.CharacterPortrait
import fr.quisuisje.ui.theme.CardNight
import fr.quisuisje.ui.theme.Coral
import fr.quisuisje.ui.theme.Gold
import fr.quisuisje.ui.theme.Ink
import fr.quisuisje.ui.theme.Mint
import fr.quisuisje.ui.theme.Muted
import fr.quisuisje.ui.theme.Night
import fr.quisuisje.ui.theme.Violet

@Composable
fun EndScreen(
    state: GameUiState,
    onReplay: () -> Unit,
    onHome: () -> Unit,
) {
    val found = state.results.filter { it.found }
    val passed = state.results.filter { !it.found }
    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(Night)
            .padding(20.dp),
    ) {
        Text("Fin de partie", color = Gold, fontWeight = FontWeight.Bold, letterSpacing = 2.sp)
        Text("Score : ${state.score}", color = Ink, fontSize = 40.sp, fontWeight = FontWeight.Black)
        Text(
            "${found.size} trouvé(s) · ${passed.size} passé(s)",
            color = Muted,
        )
        Spacer(Modifier.height(12.dp))
        LazyColumn(
            modifier = Modifier.weight(1f),
            verticalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            if (found.isNotEmpty()) {
                item { Text("Trouvés", color = Mint, fontWeight = FontWeight.Bold, fontSize = 18.sp) }
                itemsIndexed(found, key = { index, result -> "f-$index-${result.character.id}" }) { _, result ->
                    ResultRow(result.character, Mint)
                }
            }
            if (passed.isNotEmpty()) {
                item {
                    Spacer(Modifier.height(8.dp))
                    Text("Passés", color = Coral, fontWeight = FontWeight.Bold, fontSize = 18.sp)
                }
                itemsIndexed(passed, key = { index, result -> "p-$index-${result.character.id}" }) { _, result ->
                    ResultRow(result.character, Coral)
                }
            }
            if (state.results.isEmpty()) {
                item { Text("Aucun personnage joué.", color = Muted) }
            }
        }
        Spacer(Modifier.height(12.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
            OutlinedButton(onClick = onHome, modifier = Modifier.weight(1f)) {
                Text("Accueil")
            }
            Button(
                onClick = onReplay,
                modifier = Modifier.weight(1f),
                colors = ButtonDefaults.buttonColors(containerColor = Violet),
            ) {
                Text("Rejouer")
            }
        }
    }
}

@Composable
private fun ResultRow(character: PlayableCharacter, color: Color) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(16.dp))
            .background(CardNight)
            .padding(12.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        CharacterPortrait(
            character = character,
            url = character.imageUrl,
            modifier = Modifier.size(56.dp),
            initialsSize = 18.sp,
        )
        Spacer(Modifier.width(12.dp))
        Column {
            Text(character.name, color = color, fontWeight = FontWeight.Bold, fontSize = 16.sp)
            Text(character.groupTitle, color = Muted, fontSize = 13.sp)
        }
    }
}
