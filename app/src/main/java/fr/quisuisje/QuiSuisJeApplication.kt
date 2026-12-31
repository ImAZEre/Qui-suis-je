package fr.quisuisje

import android.app.Application
import coil.ImageLoader
import coil.ImageLoaderFactory
import fr.quisuisje.data.PortraitRepository
import okhttp3.OkHttpClient

class QuiSuisJeApplication : Application(), ImageLoaderFactory {
    override fun newImageLoader(): ImageLoader {
        val client = OkHttpClient.Builder()
            .addInterceptor { chain ->
                val request = chain.request().newBuilder()
                    .header("User-Agent", PortraitRepository.USER_AGENT)
                    .build()
                chain.proceed(request)
            }
            .build()
        return ImageLoader.Builder(this)
            .okHttpClient(client)
            .crossfade(true)
            .build()
    }
}
