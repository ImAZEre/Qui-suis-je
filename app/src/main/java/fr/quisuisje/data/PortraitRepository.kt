package fr.quisuisje.data

import android.content.Context
import android.net.Uri
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.io.File
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.TimeUnit

class PortraitRepository(context: Context) {
    private val client = OkHttpClient.Builder()
        .connectTimeout(8, TimeUnit.SECONDS)
        .readTimeout(8, TimeUnit.SECONDS)
        .build()
    private val memory = ConcurrentHashMap<String, String>()
    private val misses = ConcurrentHashMap.newKeySet<String>()
    private val cacheFile = File(context.cacheDir, "portrait-urls.json")
    private val diskLock = Mutex()
    private val jsonMedia = "application/json; charset=utf-8".toMediaType()

    init {
        loadDiskCache()
    }

    fun cachedUrl(character: PlayableCharacter): String? = memory[character.id]

    suspend fun resolve(character: PlayableCharacter): String? = withContext(Dispatchers.IO) {
        memory[character.id]?.let { return@withContext it }
        if (character.id in misses) return@withContext null
        val url = try {
            when (character.imageSource) {
                ImageSource.ANIME -> resolveAnime(character)
                ImageSource.WIKIPEDIA -> resolveWikipedia(character)
            }
        } catch (_: Exception) {
            null
        }
        if (url.isNullOrBlank()) {
            misses += character.id
            null
        } else {
            memory[character.id] = url
            persistDiskCache()
            url
        }
    }

    private fun resolveAnime(character: PlayableCharacter): String? {
        val queries = queryVariants(character.imageQuery)
        for (query in queries) {
            jikan(query)?.let { return it }
        }
        for (query in queries) {
            anilist(query)?.let { return it }
        }
        return null
    }

    private fun resolveWikipedia(character: PlayableCharacter): String? {
        val titles = linkedSetOf(character.wikiTitle, character.name, character.name.substringBefore(" ("))
        for (title in titles) {
            wikipedia("fr", title)?.let { return it }
        }
        for (title in titles) {
            wikipedia("en", title)?.let { return it }
        }
        return null
    }

    private fun jikan(query: String): String? {
        val url = "https://api.jikan.moe/v4/characters?q=${Uri.encode(query)}&limit=1"
        val body = get(url) ?: return null
        val data = JSONObject(body).optJSONArray("data") ?: return null
        if (data.length() == 0) return null
        val images = data.getJSONObject(0).optJSONObject("images") ?: return null
        val jpg = images.optJSONObject("jpg")
        val webp = images.optJSONObject("webp")
        return jpg?.optString("image_url")?.takeIf { it.isNotBlank() && it != "null" }
            ?: webp?.optString("image_url")?.takeIf { it.isNotBlank() && it != "null" }
    }

    private fun anilist(query: String): String? {
        val payload = JSONObject()
            .put(
                "query",
                "query (${'$'}search: String) { Character(search: ${'$'}search) { image { large } } }",
            )
            .put("variables", JSONObject().put("search", query))
            .toString()
        val request = Request.Builder()
            .url("https://graphql.anilist.co")
            .header("Accept", "application/json")
            .header("User-Agent", USER_AGENT)
            .post(payload.toRequestBody(jsonMedia))
            .build()
        val body = execute(request) ?: return null
        val image = JSONObject(body)
            .optJSONObject("data")
            ?.optJSONObject("Character")
            ?.optJSONObject("image")
            ?: return null
        return image.optString("large").takeIf { it.isNotBlank() && it != "null" }
    }

    private fun wikipedia(lang: String, title: String): String? {
        val encoded = Uri.encode(title.replace(' ', '_'))
        val url = "https://$lang.wikipedia.org/api/rest_v1/page/summary/$encoded"
        val body = get(url) ?: return null
        val json = JSONObject(body)
        val thumb = json.optJSONObject("thumbnail")?.optString("source")
        val original = json.optJSONObject("originalimage")?.optString("source")
        return thumb?.takeIf { it.isNotBlank() && it != "null" }
            ?: original?.takeIf { it.isNotBlank() && it != "null" }
    }

    private fun get(url: String): String? {
        val request = Request.Builder()
            .url(url)
            .header("Accept", "application/json")
            .header("User-Agent", USER_AGENT)
            .build()
        return execute(request)
    }

    private fun execute(request: Request): String? {
        client.newCall(request).execute().use { response ->
            if (!response.isSuccessful) return null
            return response.body?.string()
        }
    }

    private fun queryVariants(name: String): List<String> {
        val variants = linkedSetOf(name)
        val before = name.substringBefore(" (").trim()
        if (before.isNotBlank()) variants += before
        val inside = name.substringAfter("(", "").substringBefore(")").trim()
        if (inside.isNotBlank()) variants += inside
        return variants.toList()
    }

    private fun loadDiskCache() {
        if (!cacheFile.exists()) return
        try {
            val json = JSONObject(cacheFile.readText())
            json.keys().forEach { key ->
                val value = json.optString(key)
                if (value.isNotBlank()) memory[key] = value
            }
        } catch (_: Exception) {
            // Cache is optional.
        }
    }

    private suspend fun persistDiskCache() {
        diskLock.withLock {
            try {
                val json = JSONObject()
                memory.forEach { (key, value) -> json.put(key, value) }
                cacheFile.writeText(json.toString())
            } catch (_: Exception) {
                // Cache is optional.
            }
        }
    }

    companion object {
        private const val USER_AGENT = "QuiSuisJe/1.0 (Android; https://quisuisje.local)"
    }
}
