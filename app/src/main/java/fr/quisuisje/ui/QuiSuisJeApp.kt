package fr.quisuisje.ui

import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.Surface
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import fr.quisuisje.ui.screens.CountdownScreen
import fr.quisuisje.ui.screens.EndScreen
import fr.quisuisje.ui.screens.HomeScreen
import fr.quisuisje.ui.screens.PlayScreen
import fr.quisuisje.ui.screens.SetupScreen
import fr.quisuisje.ui.theme.Night

@Composable
fun QuiSuisJeApp(viewModel: GameViewModel) {
    val state by viewModel.state.collectAsStateWithLifecycle()
    Surface(modifier = Modifier.fillMaxSize(), color = Night) {
        when (state.screen) {
            Screen.HOME -> HomeScreen(onCategory = viewModel::openCategory)
            Screen.SETUP -> SetupScreen(state = state, catalog = viewModel.catalog, viewModel = viewModel)
            Screen.COUNTDOWN -> CountdownScreen(value = state.countdown, mode = state.mode)
            Screen.PLAY -> PlayScreen(state = state, viewModel = viewModel)
            Screen.END -> EndScreen(
                state = state,
                onReplay = viewModel::replay,
                onHome = viewModel::goHome,
            )
        }
    }
}
