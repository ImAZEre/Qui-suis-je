package fr.quisuisje.ui

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import coil.imageLoader
import coil.request.ImageRequest
import androidx.lifecycle.viewModelScope
import fr.quisuisje.data.CatalogRepository
import fr.quisuisje.data.CategoryKind
import fr.quisuisje.data.PlayMode
import fr.quisuisje.data.PlayableCharacter
import fr.quisuisje.data.PortraitRepository
import fr.quisuisje.data.RoundResult
import fr.quisuisje.feedback.GameFeedback
import fr.quisuisje.game.CharacterDeck
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

enum class Screen {
    HOME,
    SETUP,
    COUNTDOWN,
    PLAY,
    END,
}

data class GameUiState(
    val screen: Screen = Screen.HOME,
    val category: CategoryKind? = null,
    val mode: PlayMode = PlayMode.FOREHEAD,
    val timerSeconds: Int? = 60,
    val animeQuery: String = "",
    val selectedWorkIds: Set<String> = emptySet(),
    val animeAll: Boolean = true,
    val selectedPeriodIds: Set<String> = emptySet(),
    val historyAll: Boolean = true,
    val selectedCelebrityFilters: Set<String> = emptySet(),
    val celebritiesAll: Boolean = true,
    val countdown: Int = 3,
    val current: PlayableCharacter? = null,
    val portraitUrl: String? = null,
    val score: Int = 0,
    val remainingSeconds: Int? = 60,
    val results: List<RoundResult> = emptyList(),
    val flash: FlashKind? = null,
    val inputLocked: Boolean = false,
    val setupError: String? = null,
)

enum class FlashKind { FOUND, PASS }

class GameViewModel(application: Application) : AndroidViewModel(application) {
    val catalog = CatalogRepository(application)
    private val portraits = PortraitRepository(application)
    private val feedback = GameFeedback(application)

    private val _state = MutableStateFlow(GameUiState())
    val state: StateFlow<GameUiState> = _state.asStateFlow()

    private var deck: CharacterDeck? = null
    private var timerJob: Job? = null
    private var countdownJob: Job? = null
    private var flashJob: Job? = null

    fun openCategory(category: CategoryKind) {
        _state.update {
            it.copy(
                screen = Screen.SETUP,
                category = category,
                setupError = null,
                animeQuery = "",
            )
        }
    }

    fun goHome() {
        stopRoundJobs()
        deck = null
        _state.value = GameUiState()
    }

    fun backFromSetup() {
        _state.update { it.copy(screen = Screen.HOME, category = null, setupError = null) }
    }

    fun setMode(mode: PlayMode) {
        _state.update { it.copy(mode = mode) }
    }

    fun setTimer(seconds: Int?) {
        _state.update { it.copy(timerSeconds = seconds) }
    }

    fun setAnimeQuery(query: String) {
        _state.update { it.copy(animeQuery = query) }
    }

    fun toggleAnimeAll() {
        _state.update { it.copy(animeAll = true, selectedWorkIds = emptySet(), setupError = null) }
    }

    fun toggleWork(id: String) {
        _state.update { current ->
            val next = current.selectedWorkIds.toMutableSet()
            if (!next.add(id)) next.remove(id)
            current.copy(
                animeAll = false,
                selectedWorkIds = next,
                setupError = null,
            )
        }
    }

    fun toggleHistoryAll() {
        _state.update { it.copy(historyAll = true, selectedPeriodIds = emptySet(), setupError = null) }
    }

    fun togglePeriod(id: String) {
        _state.update { current ->
            val next = current.selectedPeriodIds.toMutableSet()
            if (!next.add(id)) next.remove(id)
            current.copy(historyAll = false, selectedPeriodIds = next, setupError = null)
        }
    }

    fun toggleCelebritiesAll() {
        _state.update {
            it.copy(celebritiesAll = true, selectedCelebrityFilters = emptySet(), setupError = null)
        }
    }

    fun toggleCelebrityFilter(id: String) {
        _state.update { current ->
            val next = current.selectedCelebrityFilters.toMutableSet()
            if (!next.add(id)) next.remove(id)
            current.copy(celebritiesAll = false, selectedCelebrityFilters = next, setupError = null)
        }
    }

    fun startRound() {
        val characters = selectedCharacters()
        if (characters.isEmpty()) {
            _state.update { it.copy(setupError = "Choisis au moins un élément pour lancer la partie.") }
            return
        }
        deck = CharacterDeck(characters)
        _state.update {
            it.copy(
                screen = Screen.COUNTDOWN,
                countdown = 3,
                score = 0,
                results = emptyList(),
                current = null,
                portraitUrl = null,
                flash = null,
                inputLocked = true,
                remainingSeconds = it.timerSeconds,
                setupError = null,
            )
        }
        countdownJob?.cancel()
        countdownJob = viewModelScope.launch {
            for (value in 3 downTo 1) {
                _state.update { it.copy(countdown = value) }
                feedback.countdownTick()
                delay(800)
            }
            feedback.countdownGo()
            beginPlay()
        }
    }

    fun onFound() = score(found = true)

    fun onPass() = score(found = false)

    fun finishEarly() {
        if (_state.value.screen == Screen.PLAY) {
            endRound()
        }
    }

    fun replay() {
        startRound()
    }

    override fun onCleared() {
        stopRoundJobs()
        feedback.release()
        super.onCleared()
    }

    private fun beginPlay() {
        val next = deck?.draw() ?: return
        _state.update {
            it.copy(
                screen = Screen.PLAY,
                current = next,
                portraitUrl = portraits.cachedUrl(next),
                inputLocked = false,
                flash = null,
            )
        }
        loadPortrait(next)
        prefetchUpcoming()
        startTimer()
    }

    private fun score(found: Boolean) {
        val snapshot = _state.value
        if (snapshot.screen != Screen.PLAY || snapshot.inputLocked) return
        val character = snapshot.current ?: return
        if (found) feedback.success() else feedback.skip()
        val result = RoundResult(character, found)
        _state.update {
            it.copy(
                inputLocked = true,
                flash = if (found) FlashKind.FOUND else FlashKind.PASS,
                score = if (found) it.score + 1 else it.score,
                results = it.results + result,
            )
        }
        flashJob?.cancel()
        flashJob = viewModelScope.launch {
            delay(650)
            if (_state.value.screen != Screen.PLAY) return@launch
            val upcoming = deck?.draw()
            if (upcoming == null) {
                endRound()
                return@launch
            }
            _state.update {
                it.copy(
                    current = upcoming,
                    portraitUrl = portraits.cachedUrl(upcoming),
                    flash = null,
                    inputLocked = false,
                )
            }
            loadPortrait(upcoming)
            prefetchUpcoming()
        }
    }

    private fun startTimer() {
        timerJob?.cancel()
        val total = _state.value.timerSeconds ?: return
        timerJob = viewModelScope.launch {
            var left = total
            _state.update { it.copy(remainingSeconds = left) }
            while (left > 0) {
                delay(1000)
                left -= 1
                _state.update { it.copy(remainingSeconds = left) }
            }
            endRound()
        }
    }

    private fun endRound() {
        stopRoundJobs()
        _state.update {
            it.copy(
                screen = Screen.END,
                flash = null,
                inputLocked = true,
            )
        }
    }

    private fun stopRoundJobs() {
        timerJob?.cancel()
        countdownJob?.cancel()
        flashJob?.cancel()
        timerJob = null
        countdownJob = null
        flashJob = null
    }

    private fun loadPortrait(character: PlayableCharacter) {
        viewModelScope.launch {
            val url = portraits.resolve(character)
            _state.update { current ->
                if (current.current?.id == character.id) current.copy(portraitUrl = url) else current
            }
        }
    }

    private fun prefetchUpcoming() {
        val upcoming = deck?.peekUpcoming(3).orEmpty()
        val app = getApplication<Application>()
        upcoming.forEach { character ->
            viewModelScope.launch {
                val url = character.imageUrl ?: portraits.resolve(character) ?: return@launch
                val request = ImageRequest.Builder(app).data(url).build()
                app.imageLoader.enqueue(request)
            }
        }
    }

    private fun selectedCharacters(): List<PlayableCharacter> {
        val state = _state.value
        return when (state.category) {
            CategoryKind.ANIME -> {
                if (state.animeAll) catalog.animeCharacters(null)
                else catalog.animeCharacters(state.selectedWorkIds)
            }
            CategoryKind.HISTORY -> {
                if (state.historyAll) catalog.historyCharacters(null)
                else catalog.historyCharacters(state.selectedPeriodIds)
            }
            CategoryKind.CELEBRITY -> {
                if (state.celebritiesAll) catalog.celebrityCharacters(null)
                else catalog.celebrityCharacters(state.selectedCelebrityFilters)
            }
            null -> emptyList()
        }
    }
}
