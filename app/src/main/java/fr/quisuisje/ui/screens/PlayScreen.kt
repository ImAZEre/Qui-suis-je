package fr.quisuisje.ui.screens

import android.hardware.Sensor
import android.hardware.SensorEvent
import android.hardware.SensorEventListener
import android.hardware.SensorManager
import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import fr.quisuisje.data.PlayMode
import fr.quisuisje.game.TiltDetector
import fr.quisuisje.ui.FlashKind
import fr.quisuisje.ui.GameUiState
import fr.quisuisje.ui.GameViewModel
import fr.quisuisje.ui.components.CharacterPortrait
import fr.quisuisje.ui.theme.Coral
import fr.quisuisje.ui.theme.Gold
import fr.quisuisje.ui.theme.Ink
import fr.quisuisje.ui.theme.Mint
import fr.quisuisje.ui.theme.Muted
import fr.quisuisje.ui.theme.Night

@Composable
fun PlayScreen(state: GameUiState, viewModel: GameViewModel) {
    val character = state.current ?: return
    if (state.mode == PlayMode.FOREHEAD) {
        ForeheadPlay(state, viewModel)
    } else {
        FaceToFacePlay(state, viewModel)
    }
}

@Composable
private fun ForeheadPlay(state: GameUiState, viewModel: GameViewModel) {
    val character = state.current ?: return
    TiltListener(enabled = !state.inputLocked, onFound = viewModel::onFound, onPass = viewModel::onPass)
    Column(
        Modifier
            .fillMaxSize()
            .background(Night)
            .padding(horizontal = 16.dp, vertical = 8.dp),
    ) {
        PlayHeader(state, onFinish = viewModel::finishEarly)
        Box(
            Modifier
                .fillMaxSize()
                .pointerInput(state.inputLocked) {
                    if (state.inputLocked) return@pointerInput
                    detectTapGestures { offset ->
                        if (offset.x < size.width / 2f) viewModel.onPass() else viewModel.onFound()
                    }
                },
        ) {
        Column(
            modifier = Modifier.fillMaxSize(),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Spacer(Modifier.height(8.dp))
            CharacterPortrait(
                character = character,
                url = state.portraitUrl,
                modifier = Modifier
                    .size(168.dp),
            )
            Spacer(Modifier.height(8.dp))
            Text(
                text = character.name,
                color = Ink,
                fontSize = 36.sp,
                fontWeight = FontWeight.Black,
                textAlign = TextAlign.Center,
            )
            Text(character.groupTitle, color = Gold, fontSize = 16.sp)
            Spacer(Modifier.weight(1f))
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                Text("← Passer", color = Coral, fontWeight = FontWeight.Bold)
                Text("Trouvé →", color = Mint, fontWeight = FontWeight.Bold)
            }
        }
        FlashOverlay(state.flash)
        }
    }
}

@Composable
private fun FaceToFacePlay(state: GameUiState, viewModel: GameViewModel) {
    val character = state.current ?: return
    Box(Modifier.fillMaxSize().background(Night)) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(20.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            PlayHeader(state, onFinish = viewModel::finishEarly)
            Spacer(Modifier.height(12.dp))
            CharacterPortrait(
                character = character,
                url = state.portraitUrl,
                modifier = Modifier
                    .fillMaxWidth()
                    .weight(1f),
            )
            Spacer(Modifier.height(12.dp))
            Text(
                text = character.name,
                color = Ink,
                fontSize = 32.sp,
                fontWeight = FontWeight.Black,
                textAlign = TextAlign.Center,
            )
            Text(character.groupTitle, color = Gold, fontSize = 16.sp)
            Spacer(Modifier.height(16.dp))
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                Button(
                    onClick = viewModel::onPass,
                    enabled = !state.inputLocked,
                    modifier = Modifier
                        .weight(1f)
                        .height(64.dp),
                    shape = RoundedCornerShape(20.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = Coral),
                ) {
                    Text("Passer", fontSize = 20.sp, fontWeight = FontWeight.Bold)
                }
                Button(
                    onClick = viewModel::onFound,
                    enabled = !state.inputLocked,
                    modifier = Modifier
                        .weight(1f)
                        .height(64.dp),
                    shape = RoundedCornerShape(20.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = Mint, contentColor = Night),
                ) {
                    Text("Trouvé !", fontSize = 20.sp, fontWeight = FontWeight.Bold)
                }
            }
        }
        FlashOverlay(state.flash)
    }
}

@Composable
private fun PlayHeader(state: GameUiState, onFinish: () -> Unit) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text("Score ${state.score}", color = Ink, fontWeight = FontWeight.Bold, fontSize = 18.sp)
        val timer = state.remainingSeconds
        Text(
            text = if (timer == null) "Illimité" else "${timer}s",
            color = if (timer != null && timer <= 10) Coral else Gold,
            fontWeight = FontWeight.Black,
            fontSize = 22.sp,
        )
        TextButton(onClick = onFinish) {
            Text("Fin", color = Muted)
        }
    }
}

@Composable
private fun FlashOverlay(flash: FlashKind?) {
    if (flash == null) return
    val color = if (flash == FlashKind.FOUND) Mint.copy(alpha = 0.55f) else Color(0xFFFF8A3D).copy(alpha = 0.55f)
    val label = if (flash == FlashKind.FOUND) "Trouvé !" else "Passé"
    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(color),
        contentAlignment = Alignment.Center,
    ) {
        Text(label, color = Color.White, fontSize = 48.sp, fontWeight = FontWeight.Black)
    }
}

@Composable
private fun TiltListener(
    enabled: Boolean,
    onFound: () -> Unit,
    onPass: () -> Unit,
) {
    val context = LocalContext.current
    val detector = remember { TiltDetector() }
    DisposableEffect(enabled) {
        if (!enabled) {
            return@DisposableEffect onDispose { }
        }
        val manager = context.getSystemService(SensorManager::class.java)
        val sensor = manager?.getDefaultSensor(Sensor.TYPE_GRAVITY)
            ?: manager?.getDefaultSensor(Sensor.TYPE_ACCELEROMETER)
        val listener = object : SensorEventListener {
            override fun onSensorChanged(event: SensorEvent) {
                // Z points out of the screen. On the forehead, screen facing the others:
                // tilt down -> Z negative -> Trouvé; tilt up -> Z positive -> Passer.
                val gesture = detector.onGravityZ(event.values[2]) ?: return
                when (gesture) {
                    TiltDetector.Gesture.FOUND -> onFound()
                    TiltDetector.Gesture.PASS -> onPass()
                }
            }

            override fun onAccuracyChanged(sensor: Sensor?, accuracy: Int) = Unit
        }
        if (manager != null && sensor != null) {
            manager.registerListener(listener, sensor, SensorManager.SENSOR_DELAY_GAME)
        }
        onDispose {
            manager?.unregisterListener(listener)
        }
    }
}
