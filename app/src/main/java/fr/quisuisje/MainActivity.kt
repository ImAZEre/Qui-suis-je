package fr.quisuisje

import android.content.pm.ActivityInfo
import android.os.Bundle
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.activity.viewModels
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import fr.quisuisje.data.PlayMode
import fr.quisuisje.ui.GameViewModel
import fr.quisuisje.ui.QuiSuisJeApp
import fr.quisuisje.ui.Screen
import fr.quisuisje.ui.theme.QuiSuisJeTheme

class MainActivity : ComponentActivity() {
    private val viewModel: GameViewModel by viewModels()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            val state by viewModel.state.collectAsStateWithLifecycle()
            LaunchedEffect(state.screen, state.mode) {
                val playing = state.screen == Screen.PLAY || state.screen == Screen.COUNTDOWN
                requestedOrientation = when {
                    playing && state.mode == PlayMode.FOREHEAD ->
                        ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE
                    else -> ActivityInfo.SCREEN_ORIENTATION_PORTRAIT
                }
                if (playing) {
                    window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                } else {
                    window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                }
            }
            BackHandler(enabled = state.screen != Screen.HOME) {
                when (state.screen) {
                    Screen.SETUP -> viewModel.backFromSetup()
                    Screen.END -> viewModel.goHome()
                    Screen.COUNTDOWN, Screen.PLAY -> viewModel.goHome()
                    Screen.HOME -> Unit
                }
            }
            QuiSuisJeTheme {
                QuiSuisJeApp(viewModel)
            }
        }
    }
}
