package fr.quisuisje.ui.screens

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.OutlinedTextFieldDefaults
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import fr.quisuisje.data.CatalogRepository
import fr.quisuisje.data.CategoryKind
import fr.quisuisje.data.PlayMode
import fr.quisuisje.ui.GameUiState
import fr.quisuisje.ui.GameViewModel
import fr.quisuisje.ui.theme.CardNight
import fr.quisuisje.ui.theme.Coral
import fr.quisuisje.ui.theme.Gold
import fr.quisuisje.ui.theme.Ink
import fr.quisuisje.ui.theme.Muted
import fr.quisuisje.ui.theme.Night
import fr.quisuisje.ui.theme.Violet

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun SetupScreen(
    state: GameUiState,
    catalog: CatalogRepository,
    viewModel: GameViewModel,
) {
    val category = state.category ?: return
    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(Night)
            .padding(20.dp),
    ) {
        TextButton(onClick = viewModel::backFromSetup) {
            Text("← Accueil", color = Gold)
        }
        Text(
            text = when (category) {
                CategoryKind.ANIME -> "Animes & Mangas"
                CategoryKind.HISTORY -> "Personnages historiques"
                CategoryKind.CELEBRITY -> "Célébrités actuelles"
            },
            color = Ink,
            fontSize = 28.sp,
            fontWeight = FontWeight.Black,
        )
        Spacer(Modifier.height(12.dp))
        Text("Mode de jeu", color = Muted, fontWeight = FontWeight.SemiBold)
        Spacer(Modifier.height(8.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            ChoiceChip("Sur le front", state.mode == PlayMode.FOREHEAD) {
                viewModel.setMode(PlayMode.FOREHEAD)
            }
            ChoiceChip("Face à face", state.mode == PlayMode.FACE_TO_FACE) {
                viewModel.setMode(PlayMode.FACE_TO_FACE)
            }
        }
        Spacer(Modifier.height(12.dp))
        Text("Chronomètre", color = Muted, fontWeight = FontWeight.SemiBold)
        Spacer(Modifier.height(8.dp))
        FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            listOf(60 to "60 s", 90 to "90 s", 120 to "120 s").forEach { (seconds, label) ->
                ChoiceChip(label, state.timerSeconds == seconds) { viewModel.setTimer(seconds) }
            }
            ChoiceChip("Illimité", state.timerSeconds == null) { viewModel.setTimer(null) }
        }
        Spacer(Modifier.height(16.dp))
        when (category) {
            CategoryKind.ANIME -> AnimePicker(state, catalog, viewModel, Modifier.weight(1f))
            CategoryKind.HISTORY -> HistoryPicker(state, catalog, viewModel, Modifier.weight(1f))
            CategoryKind.CELEBRITY -> CelebrityPicker(state, catalog, viewModel, Modifier.weight(1f))
        }
        state.setupError?.let {
            Text(it, color = Coral, modifier = Modifier.padding(vertical = 8.dp))
        }
        Button(
            onClick = viewModel::startRound,
            modifier = Modifier
                .fillMaxWidth()
                .height(56.dp),
            shape = RoundedCornerShape(18.dp),
            colors = ButtonDefaults.buttonColors(containerColor = Violet),
        ) {
            Text("Lancer la partie", fontSize = 18.sp, fontWeight = FontWeight.Bold)
        }
    }
}

@Composable
private fun AnimePicker(
    state: GameUiState,
    catalog: CatalogRepository,
    viewModel: GameViewModel,
    modifier: Modifier,
) {
    val works = remember(state.animeQuery, catalog) {
        val query = state.animeQuery.trim()
        catalog.database.anime.works.filter {
            query.isEmpty() || it.title.contains(query, ignoreCase = true)
        }
    }
    Column(modifier) {
        ChoiceChip(
            label = "Mode aléatoire (tous les animes)",
            selected = state.animeAll,
            onClick = viewModel::toggleAnimeAll,
        )
        Spacer(Modifier.height(8.dp))
        OutlinedTextField(
            value = state.animeQuery,
            onValueChange = viewModel::setAnimeQuery,
            modifier = Modifier.fillMaxWidth(),
            singleLine = true,
            placeholder = { Text("Rechercher un anime ou un manga") },
            colors = OutlinedTextFieldDefaults.colors(
                focusedTextColor = Ink,
                unfocusedTextColor = Ink,
                focusedBorderColor = Violet,
                unfocusedBorderColor = Muted,
                cursorColor = Gold,
            ),
        )
        Spacer(Modifier.height(8.dp))
        Text(
            if (state.animeAll) "${catalog.database.anime.works.size} œuvres"
            else "${state.selectedWorkIds.size} œuvre(s) sélectionnée(s)",
            color = Muted,
            fontSize = 13.sp,
        )
        Spacer(Modifier.height(8.dp))
        LazyVerticalGrid(
            columns = GridCells.Adaptive(150.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            modifier = Modifier.fillMaxSize(),
        ) {
            items(works, key = { it.id }) { work ->
                val selected = !state.animeAll && work.id in state.selectedWorkIds
                SelectTile(
                    title = work.title,
                    subtitle = "${work.characters.size} pers.",
                    selected = selected,
                    onClick = { viewModel.toggleWork(work.id) },
                )
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun HistoryPicker(
    state: GameUiState,
    catalog: CatalogRepository,
    viewModel: GameViewModel,
    modifier: Modifier,
) {
    Column(modifier) {
        ChoiceChip("Toutes les périodes", state.historyAll, viewModel::toggleHistoryAll)
        Spacer(Modifier.height(12.dp))
        FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            catalog.database.history.periods.forEach { period ->
                val selected = !state.historyAll && period.id in state.selectedPeriodIds
                ChoiceChip("${period.title} · ${period.characters.size}", selected) {
                    viewModel.togglePeriod(period.id)
                }
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun CelebrityPicker(
    state: GameUiState,
    catalog: CatalogRepository,
    viewModel: GameViewModel,
    modifier: Modifier,
) {
    Column(modifier) {
        ChoiceChip("Toutes les célébrités", state.celebritiesAll, viewModel::toggleCelebritiesAll)
        Spacer(Modifier.height(12.dp))
        FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            catalog.database.celebrities.filters.forEach { filter ->
                val selected = !state.celebritiesAll && filter.id in state.selectedCelebrityFilters
                ChoiceChip(filter.title, selected) {
                    viewModel.toggleCelebrityFilter(filter.id)
                }
            }
        }
        Spacer(Modifier.height(12.dp))
        Text(
            "Affaires et Sciences & Politique filtrent les fiches existantes, sans les dupliquer.",
            color = Muted,
            fontSize = 13.sp,
        )
    }
}

@Composable
private fun ChoiceChip(label: String, selected: Boolean, onClick: () -> Unit) {
    val shape = RoundedCornerShape(16.dp)
    Text(
        text = label,
        color = if (selected) Night else Ink,
        fontWeight = FontWeight.SemiBold,
        modifier = Modifier
            .clip(shape)
            .background(if (selected) Gold else CardNight)
            .border(1.dp, if (selected) Gold else Color(0xFF3B2A58), shape)
            .clickable(onClick = onClick)
            .padding(horizontal = 14.dp, vertical = 10.dp),
    )
}

@Composable
private fun SelectTile(
    title: String,
    subtitle: String,
    selected: Boolean,
    onClick: () -> Unit,
) {
    val shape = RoundedCornerShape(18.dp)
    Column(
        modifier = Modifier
            .clip(shape)
            .background(if (selected) Color(0xFF4C1D95) else CardNight)
            .border(1.dp, if (selected) Gold else Color(0xFF3B2A58), shape)
            .clickable(onClick = onClick)
            .padding(12.dp),
    ) {
        Text(title, color = Ink, fontWeight = FontWeight.Bold, fontSize = 14.sp, maxLines = 3)
        Spacer(Modifier.height(4.dp))
        Text(subtitle, color = Muted, fontSize = 12.sp)
    }
}
