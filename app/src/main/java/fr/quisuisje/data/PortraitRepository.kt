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

    fun cachedUrl(character: PlayableCharacter): String? {
        character.imageUrl?.takeIf { it.isNotBlank() }?.let { return it }
        return memory[character.id]
    }

    suspend fun resolve(character: PlayableCharacter): String? = withContext(Dispatchers.IO) {
        cachedUrl(character)?.let { url ->
            memory[character.id] = url
            return@withContext url
        }
        if (character.id in misses) return@withContext null
        val lookup = try {
            when (character.imageSource) {
                ImageSource.ANIME -> resolveAnime(character)
                ImageSource.WIKIPEDIA -> resolveWikipedia(character)
            }
        } catch (_: Exception) {
            Lookup(url = null, complete = false)
        }
        val url = lookup.url
        if (url.isNullOrBlank()) {
            // Only remember a miss when every source answered and none had an image.
            if (lookup.complete) misses += character.id
            null
        } else {
            memory[character.id] = url
            persistDiskCache()
            url
        }
    }

    private fun resolveAnime(character: PlayableCharacter): Lookup {
        var complete = true
        val queries = queryVariants(character.imageQuery) + queryVariants(character.name)
        for (query in queries.distinct()) {
            when (val hit = jikan(query)) {
                is SourceHit.Found -> return Lookup(hit.url, complete = true)
                SourceHit.Miss -> Unit
                SourceHit.Error -> complete = false
            }
        }
        for (query in queries.distinct()) {
            when (val hit = anilist(query)) {
                is SourceHit.Found -> return Lookup(hit.url, complete = true)
                SourceHit.Miss -> Unit
                SourceHit.Error -> complete = false
            }
        }
        return Lookup(null, complete)
    }

    private fun resolveWikipedia(character: PlayableCharacter): Lookup {
        var complete = true
        val titles = linkedSetOf(
            character.wikiTitle,
            character.name,
            character.name.substringBefore(" (").trim(),
        ).map { it.trim().trimEnd('.') }.filter { it.isNotBlank() }
        for (lang in listOf("fr", "en")) {
            for (title in titles) {
                when (val hit = wikipedia(lang, title)) {
                    is SourceHit.Found -> return Lookup(hit.url, complete = true)
                    SourceHit.Miss -> Unit
                    SourceHit.Error -> complete = false
                }
            }
        }
        return Lookup(null, complete)
    }

    private fun jikan(query: String): SourceHit {
        val url = "https://api.jikan.moe/v4/characters?q=${Uri.encode(query)}&limit=3"
        val body = get(url) ?: return SourceHit.Error
        return try {
            val data = JSONObject(body).optJSONArray("data") ?: return SourceHit.Miss
            for (index in 0 until data.length()) {
                val images = data.getJSONObject(index).optJSONObject("images") ?: continue
                val jpg = images.optJSONObject("jpg")
                val webp = images.optJSONObject("webp")
                val image = jpg?.optString("image_url")?.takeIf { it.isNotBlank() && it != "null" }
                    ?: webp?.optString("image_url")?.takeIf { it.isNotBlank() && it != "null" }
                if (!image.isNullOrBlank() && "questionmark" !in image) {
                    return SourceHit.Found(image)
                }
            }
            SourceHit.Miss
        } catch (_: Exception) {
            SourceHit.Error
        }
    }

    private fun anilist(query: String): SourceHit {
        val payload = JSONObject()
            .put(
                "query",
                "query (${'$'}search: String) { Page(perPage: 5) { characters(search: ${'$'}search) { image { large } } } }",
            )
            .put("variables", JSONObject().put("search", query))
            .toString()
        val request = Request.Builder()
            .url("https://graphql.anilist.co")
            .header("Accept", "application/json")
            .header("User-Agent", USER_AGENT)
            .post(payload.toRequestBody(jsonMedia))
            .build()
        val body = execute(request) ?: return SourceHit.Error
        return try {
            val characters = JSONObject(body)
                .optJSONObject("data")
                ?.optJSONObject("Page")
                ?.optJSONArray("characters")
                ?: return SourceHit.Miss
            for (index in 0 until characters.length()) {
                val image = characters.getJSONObject(index)
                    .optJSONObject("image")
                    ?.optString("large")
                    ?.takeIf { it.isNotBlank() && it != "null" && "default" !in it }
                if (!image.isNullOrBlank()) return SourceHit.Found(image)
            }
            SourceHit.Miss
        } catch (_: Exception) {
            SourceHit.Error
        }
    }

    private fun wikipedia(lang: String, title: String): SourceHit {
        val encoded = Uri.encode(title.replace(' ', '_'))
        val url = "https://$lang.wikipedia.org/api/rest_v1/page/summary/$encoded"
        val body = get(url) ?: return SourceHit.Error
        if (body.isBlank()) return SourceHit.Miss
        return try {
            val json = JSONObject(body)
            if (json.optString("type") == "disambiguation") return SourceHit.Miss
            val thumb = json.optJSONObject("thumbnail")?.optString("source")
            val original = json.optJSONObject("originalimage")?.optString("source")
            val image = thumb?.takeIf { it.isNotBlank() && it != "null" }
                ?: original?.takeIf { it.isNotBlank() && it != "null" }
            if (image.isNullOrBlank()) SourceHit.Miss else SourceHit.Found(image)
        } catch (_: Exception) {
            SourceHit.Error
        }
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
        return try {
            client.newCall(request).execute().use { response ->
                if (response.code == 404) return ""
                if (!response.isSuccessful) return null
                response.body?.string()
            }
        } catch (_: Exception) {
            null
        }
    }

    private fun queryVariants(name: String): List<String> {
        val cleaned = name.trim().trimEnd('.')
        val variants = linkedSetOf(cleaned)
        val before = cleaned.substringBefore(" (").trim()
        if (before.isNotBlank()) variants += before
        val inside = cleaned.substringAfter("(", "").substringBefore(")").trim()
        if (inside.isNotBlank()) variants += inside
        return variants.filter { it.isNotBlank() }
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

    private data class Lookup(val url: String?, val complete: Boolean)

    private sealed class SourceHit {
        data class Found(val url: String) : SourceHit()
        data object Miss : SourceHit()
        data object Error : SourceHit()
    }

    companion object {
        const val USER_AGENT = "QuiSuisJe/1.0 (Android; https://github.com/ImAZEre/Qui-suis-je)"
    }
}
